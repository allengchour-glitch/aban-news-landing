// x, z, Gegenstand, Drehung in Grad. Die Achsen und die Treppen bleiben frei.
// Die Stationen liegen jeweils links und rechts vom Eingang und im Rückraum.
const szenen=[
  // Villa · Handtuchservice, Saftbar, Liegeplatz und Surfverleih
  [[-3,-4,-24],[-3,-2,-32,30],[-2,-3,-20,20],
   [2,-3,-33],[3,-3,-21],[4,-3,-26],[4,-2,-28,-45],
   [-4,3,-26],[-3,2,-20,125],[-2,3,-23], [2,3,-22,-60],[3,4,-22,-60],[2,5,-27]],
  // Galerie · Schneidertisch, Schminkplatz, Parfümerie und Salon
  [[-3,-3,-32,20],[-2,-4,-20],[-3,-2,-21],
   [2,-3,-33,-15],[3,-4,-25,-35],[4,-3,-27],[4,-2,-23,-45],
   [-4,4,-25,145],[-3,4,-22],[-2,3,-24],[2,2,-27],[3,4,-26,180],[2,5,-28]],
  // Terminal · Gepäckband, Abfertigung, Luftfracht und Wartebereich
  [[-3,-4,-21],[-3,-3,-32],[-2,-3,-32],[-2,-2,-26],
   [2,-3,-20],[3,-3,-20],[4,-3,-33],[4,-2,-25,-65],
   [-4,2,-22],[-4,3,-22],[-3,4,-27],[-2,4,-26],[2,3,-21],[3,4,-25,180]],
  // Markt · Gemüsestand, Bäckerei, Imker und Blumenverkauf
  [[-3,-3,-22],[-2,-3,-32],[-3,-2,-20],[-2,-4,-27],
   [2,-3,-33],[3,-3,-21],[4,-3,-21],[4,-2,-23],
   [-4,3,-25],[-3,4,-25],[-2,4,-26],[2,3,-24],[3,4,-24],[2,5,-27]],
  null,
  // Pier · Dosenwerfen, Zuckerwatte, Eisverkauf und Badesteg
  [[-3,-4,-24],[-3,-3,-32],[-2,-3,-32],[-3,-2,-22],
   [2,-2,-33,-18],[3,-3,-22],[4,-3,-21,-10],
   [-4,4,-20,180],[-3,4,-25],[-2,3,-27],[2,3,-23],[3,4,-23],[2,5,-26]],
  // Feuerhain · Schmiede, Holzlager, Brunnen und Bienenwiese
  [[-3,-4,-24],[-3,-3,-32],[-2,-2,-20,35],
   [2,-3,-33],[3,-3,-22],[4,-3,-22],[4,-2,-25],
   [-3,3,-21],[-4,4,-28],[-2,4,-25],[2,2,-26],[3,4,-23],[2,4,-23]],
  // Eisbrecher · Messstation, Fischerei, Expedition und Pinguinkolonie
  [[-3,-4,-26],[-3,-3,-32,22],[-2,-3,-28],
   [2,-3,-33],[3,-2,-23,-48],[4,-3,-21],[4,-4,-21],
   [-4,3,-24],[-3,3,-22,90],[-2,4,-25],[2,3,-20],[3,4,-23,-140],[2,5,-23]],
  // Mars · Probenlabor, Ladestation, Solarfeld und Landekapsel
  [[-3,-4,-22],[-3,-2,-32,18],[-2,-3,-23],
   [2,-3,-33],[3,-3,-24],[4,-3,-27],[4,-2,-20,-45],
   [-4,3,-25],[-3,3,-25],[-2,4,-21],[2,3,-26],[3,4,-28],[2,5,-22]],
  // Piraten · Navigation, Schatzlager, Bordgeschütze und Fischerkai
  [[-3,-4,-21],[-3,-3,-32],[-2,-3,-25],[-3,-2,-26],
   [2,-3,-33,-15],[3,-4,-23],[4,-3,-24],[4,-2,-26],
   [-4,3,-20,90],[-4,4,-20,90],[-2,4,-24],[2,3,-22],[3,4,-22],[2,5,-27]],
  // Zuckerwatte · Backstube, Eistheke, Pralinen und Kaugummi
  [[-3,-3,-32],[-2,-3,-22],[-3,-2,-20],
   [2,-3,-33],[3,-3,-24],[4,-3,-24],[4,-2,-27],
   [-4,3,-25],[-3,4,-26],[-2,4,-25],[2,3,-23],[3,4,-23],[2,5,-21]],
  // Drachenhain · Schriftrollen, Drachennest, Alchemie und Kristallquelle
  [[-3,-3,-32,14],[-2,-3,-23],[-3,-2,-24],
   [2,-3,-33],[3,-4,-22],[4,-3,-21],[4,-2,-27],
   [-4,3,-25],[-3,4,-23],[-2,4,-24],[2,3,-22],[3,4,-22],[2,5,-26]],
  // Kai · Windenhaus, Hafenmeister, Kühlkette und Palettenlager
  [[-3,-4,-7],[-3,-3,-32],[-2,-3,-7],[-3,-2,-8],
   [2,-3,-33],[3,-3,-27],[4,-3,-15],[4,-2,-28],
   [-4,3,-14],[-3,4,-14],[-2,4,-11],[2,3,-11],[3,4,-6],[2,5,-11]]
];
export function platzplan(n){
  return new Map(szenen[n].map(([x,z,typ,winkel=0])=>[x+","+z,{typ,winkel}]));
}

// Vorhandene Möbel den vier ausgeschilderten Bezirken zuordnen.
// Reihenfolge wie die Schilder im Spiel: Norden, Westen, Süden, Osten.
const bezirke=[
  [[-21,-23,101],[-22,-27,4],[-20,-25,1,3],[-24,-26,-28,2,105]],
  [[-20,-25,5],[-21,-23,-27],[-22,-24,-28],[-26,1,106]],
  [[-24,-25,8],[-20,-21,7,107],[-22,-26,6],[-23,-27,-28,103,106]],
  [[-20,-23,9,10],[-21,-26,6],[-22,-25,5],[-24,-27,-28,105]],
  null,
  [[-23,4,100],[-21,-24,106],[-20,-25,-27,12],[-22,-26,-28,101]],
  [[-25,-28,13],[-20,-24,10],[-21,-27,-23],[-22,-26,14,2,105]],
  [[-20,-23,15],[-26,-27,103],[-22,-24,-25,10,107],[-21,-28,14]],
  [[-21,-25,16],[-22,-24,-27,11],[-20,-28,8],[-23,-26,6]],
  [[-20,-25,-26],[-21,-22,13],[-23,-24,17],[-27,-28,2,4,100]],
  [[-23,-25,18],[-20,-22,9],[-24,-27,6],[-21,-26,-28,12]],
  [[-20,-22,19],[-23,-24,-28],[-25,-26],[-21,-27,14,10]],
  [[-27,8,103],[-26,7,107],[13,101,106],[-28,100,102,10]]
];
export function einrichten(n,teile){
  const zone=new Map();
  bezirke[n].forEach((liste,i)=>liste.forEach(typ=>zone.set(typ,i)));
  const orte=teile.filter(t=>t.winkel===undefined && zone.has(t.typ));
  const richtung=({x,z})=>Math.abs(x)>Math.abs(z)?x<0?1:3:z<0?0:2;
  // Nur tauschen, wenn mindestens ein Platz besser passt und keiner schlechter.
  for(const t of orte){
    const ziel=zone.get(t.typ),ort=richtung(t);
    if(ziel===ort)continue;
    let tausch;
    for(const k of orte){
      if(richtung(k)!==ziel || zone.get(k.typ)===ziel)continue;
      tausch=k;
      if(zone.get(k.typ)===ort)break;
    }
    if(tausch)[t.typ,tausch.typ]=[tausch.typ,t.typ];
  }
}
