import {grundplan} from "./wohnung.mjs?v=790fda56c764";
import {grundriss,liftort} from "./stockwerke.mjs?v=23";
import {hotelplan,ebene} from "./hotel.mjs?v=20";
import {sprungStart,fliegen,durchgaenge,amLift} from "./flucht.mjs?v=20";
import {gleich,lauf,stufe,eintritt,hoehe} from "./etagen.mjs?v=14";

// Der Gastgeber berechnet Bewegungen, Sichtlinien, Treffer und Punkte.
export const hafen = 12;
export const welten = [
  ["Villa Laguna", 0xffcf9f, 0x13968a, 0xfee4bb, 0xf57552, [1, 2, 3, 4], "Pool"],
  ["Galerie Aurora", 0xd2e6fd, 0x674297, 0xffdce2, 0xf75492, [5, 2, 1, 6], "Mode"],
  ["Terminal 7", 0x9adcef, 0x337b99, 0xdce6ed, 0xff9933, [7, 8, 6, 2], "Gates"],
  ["Frischemarkt", 0xffedbc, 0x327058, 0xffefce, 0xf14641, [9, 10, 5, 6], "Obst"],
  ["Hotel Mitternacht", 0x484075, 0x35294a, 0x93586e, 0xffbc68, [1, 3, 7, 11], "Suiten"],
  ["Sonnenpier", 0xffc891, 0x24899d, 0xf7c793, 0xe73758, [12, 10, 4, 6], "Riesenrad"],
  ["Feuerhain", 0xbfe197, 0x416b40, 0x99bd6a, 0xe77c49, [13, 14, 2, 10], "Altstadt"],
  ["Eisbrecher", 0xb9d6fa, 0x447aa8, 0xc6edff, 0xff6238, [15, 14, 7, 10], "Polarstation"],
  ["Marsbasis", 0x351e51, 0x453455, 0xd38b70, 0xff863c, [16, 8, 11, 6], "Krater"],
  ["Piratenbucht", 0x6cf0df, 0xa44a26, 0xffdb91, 0xe54135, [17, 13, 2, 4], "Schatzinsel"],
  ["Zuckerwatte", 0xffc7de, 0xad62b8, 0xffe2e9, 0x6be4dc, [18, 12, 5, 9], "Bonbonfabrik"],
  ["Drachenhain", 0x71609d, 0x493b66, 0x759b7a, 0xffaa3a, [19, 3, 14, 10], "Zauberwald"],
  ["Sonnenkai", 0xffc898, 0x275573, 0x89949f, 0xffaf39, [10,13,8,7], "Containerhafen"],
];
export const ereignisse = [
  "Poolwelle · seitliche Strömung!",
  "Schlussverkauf · doppeltes Gold!",
  "Rückenwind · alle sprinten!",
  "Bananenalarm · Rutschgefahr!",
  "Stromausfall · Licht aus!",
  "Karussell · alle hüpfen!",
  "Blütenfest · Tänze zählen doppelt!",
  "Blitzeis · lange Bremswege!",
  "Schwerelos · große Sprünge!",
  "Goldrausch · alle Münzen zurück!",
  "Zuckerschock · Kostüme wechseln!",
  "Drachennebel · kurze Sicht!",
  "Hafenpfiff · hör, aus welcher Richtung er kommt!",
];
export const dinge = [
  "Figur",
  "Sessel",
  "Palme",
  "Lampe",
  "Schwimmring",
  "Tasche",
  "Dose",
  "Koffer",
  "Kegel",
  "Melone",
  "Kiste",
  "Fernseher",
  "Popcorn",
  "Fass",
  "Tanne",
  "Schneemann",
  "Rakete",
  "Schatztruhe",
  "Lolli",
  "Pilz",
];
// Eigener Nummernbereich außerhalb der dynamisch erzeugten Kulissen.
Object.assign(dinge,{100:"Boje",101:"Kühlbox",102:"Hummerkorb",103:"Scheinwerfer",
  104:"Teekanne",105:"Kaktus",106:"Radio",107:"Reisetasche"});
export const farben = [0x28d4cf, 0xff7055, 0xbd92ff, 0xffc344, 0x7ccb55, 0xf982c5];
export const abstand = (a, b) => a.og===undefined || b.og===undefined
  ? Math.hypot(a.x-b.x,a.z-b.z)
  : gleich(a,b) ? Math.hypot(a.x-b.x,a.z-b.z,hoehe*(stufe(a)-stufe(b))) : Infinity;
export const randfeld = 11;
export const garten = [
  { x: 0, z: -9 },
  { x: 0, z: 9 },
  { x: -7, z: 0 },
  { x: 7, z: 0 },
];
export const punkte = [
  [0, 0],
  [-6, -6],
  [6, 6],
  [6, -6],
  [-6, 6],
  [0, -6],
  [0, 6],
  [-6, 0],
  [6, 0],
  [-3, 0],
  [3, 0],
  [0, 3],
];
const ladung = {C:-4,L:-5,G:-6,R:-7,B:-8,T:-9,H:-10,P:-11,S:-12,D:-13,N:-14,E:-15,W:-16,F:13,K:10,A:7,V:8};
// Jeder Kai hat eine eigene Silhouette. Zeilen laufen vom Platz nach außen.
// Freie Querstraßen trennen die Blöcke, diagonale Gassen verbinden die Bezirke.
const hoefe = [
  [[".....",".V.RR","...G.",".L...",".L.KP"],["..A..","R..LL","...LL","G....","..K.V"]],
  [[".....","..KK.","....L",".CC.L",".CC.."],["..PL.",".F.L.","....A","CCC..","...K."]],
  [[".....",".F.SS","...SS",".D...",".D.B."],["..B..","S..FF","S....","..DD.","E...."]],
  [[".....",".N.HH","...HH",".B..W",".E.V."],[".W...","..HH.","E.HH.","....T","..PN."]],
];
import {stadtplan} from "./stadt.mjs?v=d9579b48693a";
export function karte(n, a = randfeld, platz=false, planNr=0) {
  if(platz&&n===0&&planNr<0)return kollision(grundplan(a,-planNr-1),a);
  if(platz&&n===6&&a===randfeld)return kollision(stadtplan(a),a);
  if(!platz){
    const stock=[0,1,2].map(og=>{
      const f=kollision(n===4?hotelplan(a,og,planNr):grundriss(n,a,og,planNr,welten[n][5]),a);
      f.welt=n;
      const {x,z,quer}=liftort(n);
      f.lift={x,z,og};
      f.tore=[{x,z,quer,breite:3},
        ...durchgaenge(f,a).filter(q=>Math.hypot(q.x-x,q.z-z)>3)];
      return f;
    });
    return verbinden(stock);
  }
  const innen = a - 1;
  const teile = [],
    block = new Set(),
    key = (x, z) => x + (a * 2 + 1) * z;
  let seed = 170 + n * 913;
  const zufall = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  function add(x, z, typ) {
    teile.push({ x, z, typ });
    block.add(key(x, z));
  }
  for (let i = -a; i <= a; i++) {
    add(i, -a, -1);
    add(i, a, -1);
    if (Math.abs(i) < a) {
      add(-a, i, -1);
      add(a, i, -1);
    }
  }
  const arten = welten[n][5];
  for (let x = -innen; x <= innen; x++)
    for (let z = -innen; z <= innen; z++) {
      if (n===hafen) {
        // Vier Ladehöfe um die freien Hauptachsen. Ein Feld zwischen den Höfen
        // bleibt als Fluchtweg offen. Münzen, Schächte und Starts bleiben frei.
        if (Math.max(Math.abs(x),Math.abs(z))===innen || !x || !z || !(x%6) || !(z%6) || (!(x%3) && !(z%3))) continue;
        if (Math.abs(x)===Math.abs(z)) continue;
        const quer=Math.abs(x)>Math.abs(z);
        const hof=quer ? x<0 ? 1 : 3 : z<0 ? 0 : 2;
        const u=Math.abs(quer ? z : x)-1, v=Math.abs(quer ? x : z)-1;
        const variante=(Math.floor(u/6)+Math.floor(v/6)+(quer ? z<0 : x>0))%2;
        const plan=hoefe[hof][variante];
        const k=plan[v%6][u%6];
        if (k!==".") add(x,z,ladung[k]);
        continue;
      }
      if (!(x % 3) || !(z % 3)) continue;
      if (n === 0 && x < -3 && z < -3) {
        add(x, z, -2);
        continue;
      }
      if (n === 6 && Math.abs(x) === 5 && Math.abs(z) === 5) {
        add(x, z, -3);
        continue;
      }
      const r = zufall();
      if (n === 2 && Math.abs(z) < 3) continue;
      if (n === 5 && Math.abs(x) < 3 && Math.abs(z) < 3) continue;
      if (n === 6 && x * x + z * z < 11) continue;
      if (n === 4 && Math.abs(x) < 3 && Math.abs(z) < 3) continue;
      if (r < 0.16) continue;
      if ((n === 3 && Math.abs(x) % 3 === 1) || (n === 2 && z === -4) || r < 0.34) add(x, z, -1);
      else add(x, z, arten[Math.floor(zufall() * 4)]);
    }
  // Gleiche Zufallsfolge auf jedem Gerät. Die vier Hauptachsen und alle
  // Startpunkte bleiben erhalten, nur die bewegliche Einrichtung wechselt.
  if(planNr){
    seed=1+((planNr>>>0)%2147483646);
    const mobil=teile.filter(t=>t.typ>0);
    for(let i=mobil.length-1;i>0;i--){
      const j=Math.floor(zufall()*(i+1));
      [mobil[i].typ,mobil[j].typ]=[mobil[j].typ,mobil[i].typ];
    }
  }
  // Nischen am Rand der Wege. Ein freier Ring oder ein zusammenhängender
  // Bogen um das neue Objekt garantiert, dass kein Weg abgeschnitten wird.
  const deko = n===hafen ? [100,101,102,103,105,106,107,104] :
    [[105,101,107],[104,106,107],[103,107,106],[105,104,101],[104,107,106],
     [100,101,106],[105,104,107],[101,103,107],[105,103,106],[100,102,101],
     [104,101,106],[104,105,103]][n];
  const ring=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]];
  const plaetze=[];
  for(let x=-innen+1;x<innen;x++) for(let z=-innen+1;z<innen;z++){

    if(n===hafen && Math.min(Math.abs(x),Math.abs(z))===1 && Math.max(Math.abs(x),Math.abs(z))<=5) continue;
    if(!x || !z || x*x+z*z<13 || block.has(key(x,z)) || (!(x%3)&&!(z%3))) continue;
    if(n===hafen ? !(x%6)||!(z%6)||Math.abs(x)===Math.abs(z) : !(x%3)||!(z%3)) continue;
    plaetze.push({x,z,los:zufall()});
  }
  const nischen=[];
  let gesetzt=0;
  for(const {x,z} of plaetze.sort((a,b)=>a.los-b.los)){
    if(gesetzt>=Math.round(a*a*(n===hafen ? .31 : .18))) break;
    const belegt=ring.map(([i,j])=>block.has(key(x+i,z+j)));
    if(belegt.filter((b,i)=>b&&!belegt[(i+1)%8]).length>1 || belegt.filter(Boolean).length>4) continue;
    // Auch die Kulisse enthält echte Paare. Ein doppeltes Objekt allein
    // verrät damit keinen Spieler, der sich neben sein Vorbild stellt.
    let typ=deko[gesetzt%deko.length];
    if(planNr && gesetzt>=deko.length && zufall()<.55){
      const nachbar=teile.find(o=>o.typ>0 && Math.abs(o.x-x)+Math.abs(o.z-z)===1);
      if(nachbar)typ=nachbar.typ;
    }
    add(x,z,typ);
    nischen.push(teile.at(-1));
    gesetzt++;
  }
  // Den Stadtplatz und das Menü weiterhin auf dem bisherigen Plan aufbauen.
  const wegzone=(x,z)=>Math.min(Math.abs(x),Math.abs(z))<=1 || Math.abs(x)<=3 && Math.abs(z)<=7;
  const behalten=new Map(),entfernt=new Set();
  for(let i=teile.length-1;i>=0;i--){
    const t=teile[i],{x,z,typ}=t;
    if(Math.max(Math.abs(x),Math.abs(z))===a || typ===-19)continue;
    if(wegzone(x,z)){
      block.delete(key(x,z));
      teile.splice(i,1);
      entfernt.add(typ);
    }else behalten.set(typ,(behalten.get(typ)||0)+1);
  }
  for(const typ of entfernt){
    if(behalten.has(typ)||[-1,-17,-18].includes(typ))continue;
    const ersatz=teile.filter(t=>(t.typ>0 || t.typ<=-20) && behalten.get(t.typ)>1)
      .sort((a,b)=>behalten.get(b.typ)-behalten.get(a.typ))[0];
    if(!ersatz)continue;
    behalten.set(ersatz.typ,behalten.get(ersatz.typ)-1);
    ersatz.typ=typ;
    behalten.set(typ,1);
  }
  return kollision(teile,a);
}
function kollision(teile,a){
  const innen=a-1,key=(x,z)=>x+(a*2+1)*z;
  const block=new Set(teile.map(t=>key(t.x,t.z)));
  // Kreis gegen die nächste Kante jeder benachbarten Zelle. Die Hand
  // hat beim Laufen noch Platz, auch in einer ein Feld breiten Gasse.
  const waende=new Set(teile.filter(t=>t.typ<0 && t.typ>-20).map(t=>key(t.x,t.z)));
  function frei(x, z, sprungX, sprungZ) {
    if (Math.max(Math.abs(x), Math.abs(z)) > innen + .11) return false;
    for (let i=Math.floor(x);i<=Math.ceil(x);i++)
      for (let j=Math.floor(z);j<=Math.ceil(z);j++) {
        if ((i===sprungX && j===sprungZ) || !block.has(key(i,j))) continue;
        const halb=waende.has(key(i,j)) ? .49 : .38;
        const dx=Math.max(0,Math.abs(x-i)-halb), dz=Math.max(0,Math.abs(z-j)-halb);
        if (dx*dx+dz*dz < .29*.29) return false;
      }
    return true;
  }
  function blick(a, b) {
    if(a.og!==undefined && b.og!==undefined && !gleich(a,b))return false;
    const l = Math.ceil(Math.hypot(a.x-b.x,a.z-b.z)*6);
    for (let i = 1; i < l; i++)
      if (block.has(key(Math.round(a.x + ((b.x - a.x) * i) / l), Math.round(a.z + ((b.z - a.z) * i) / l))))
        return false;
    return true;
  }
  return {teile,frei,blick};
}
function verbinden(stock){
  const [unten,oben,keller]=stock;
  const blick=unten.blick;
  unten.blick=(a,b)=>a.og ? stock[a.og].blick(a,b) : blick(a,b);
  for(const [og,f] of stock.entries()){
    const test=f.frei;
    f.og=og;
    f.frei=(x,z,u,v)=>test(x,z,u,v) && (!lauf(x,z) || (og ? Math.abs(z)>=3.25 : Math.abs(z)<=3.75));
    f.laufen={frei:(x,z)=>test(x,z)};
    f.route={frei:(x,z)=>f.frei(x,z)&&!lauf(x,z)};
  }
  if(keller)unten.keller=keller;
  unten.oben=oben;
  return unten;
}
export function neu() {
  return { phase: "platz", welt: 0, zeit: 0, nr: 0, seq: 0, max: 1, spieler: [], effekte: [], haus: null };
}
export function person(id, name, farbe = 0, hut = 0) {
  return {
    id,
    name,
    farbe,
    hut,
    og: 0,
    x: 0,
    z: 0,
    w: 0,
    form: 0,
    punkte: 0,
    gold: 0,
    serien: 0,
    faenge: 0,
    tricks: 0,
    aus: false,
    tanz: 0,
    schutz: 0,
    cd: {},
    dabei: true,
  };
}
export const dauer = {
  quak: 0.42,
  sprung: 1.1,
  lift: 6,
  keller: 6,
  drehen: .25,
  kopie: 14,
  tausch: 5,
  spur: 13,
  sprint: 6,
  wechsel: 2,
  geist: 18,
  pfiff: 6,
  tanz: 3,
  tunnel: 5,
  fang: 0.75,
  scan: 18,
};
export const vorlauf = radius => 20 + (radius-11)*4/3;
export function start(s, n, max, weiter = false, solo = false, planNr = 0) {
  s.radius ??= randfeld;
  s.level ??= 1;
  s.dauer = [140, 110, 85][s.level] + (s.radius - 11) * 4;
  s.geld = [];
  s.kopien = [];
  s.schalen = [];
  s.torte = null;
  s.einsatz = 0;
  s.puls = 0;
  for (let x = -s.radius + 2; x < s.radius; x += 3)
    for (let z = -s.radius + 2; z < s.radius; z += 3) {
      if ((x || z) && (x + z) % 6 !== 0 && !lauf(x,z)) s.geld.push({ x, z, og:Math.abs(x+2*z)%2, weg: false });
    }
  if (!weiter) {
    s.nr = 0;
    s.max = max;
    for (const p of s.spieler) p.punkte = 0;
  }
  s.nr++;
  s.welt = n;
  s.phase = "verstecken";
  s.zeit = s.vorlauf = solo ? vorlauf(s.radius) : 15;
  s.planNr=planNr;
  s.pfiffIn=solo ? 16 : 0;
  s.pfiffNr=0;
  s.scanRadius=solo ? [0,8,5][s.level] : 0;
  // Drei kleine Schätze an wechselnden, freien Stellen hinter den Requisiten.
  const feld=karte(n,s.radius,false,planNr);
  s.geld=s.geld.filter(m=>feld.route.frei(m.x,m.z)&&ebene(feld,m).route.frei(m.x,m.z));
  for(const m of s.geld)if(m.og && feld.keller.route.frei(m.x,m.z) && m.z>0)m.og=2;
  {
    // Je eine Truhe pro Stockwerk, mit Abstand vom Eingang des Lifts.
    const etagen=[feld,feld.oben,feld.keller];
    s.schaetze=etagen.map((f,og)=>{
      const stellen=[];
      for(const t of f.teile){
        if(t.typ>-20 && t.typ<0)continue;
        for(const d of [-1,1]){
          const x=t.x+d,z=t.z;
          if(Math.hypot(x,z)<5||Math.hypot(x-f.lift.x,z-f.lift.z)<4||!x||!z||(!(x%3)&&!(z%3)))continue;
          if(f.route.frei(x,z)&&feld.oben.route.frei(x,z))stellen.push({x,z,og});
        }
      }
      return stellen[Math.floor(Math.random()*stellen.length)]||{x:0,z:7,og};
    });
  }
  s.effekte = [];
  s.haus = null;
  const da = s.spieler.filter((p) => p.dabei);
  const alt = da.findIndex((p) => p.id === s.sucher);
  s.sucher = da[(alt + 1) % da.length].id;
  let k = 1;
  for (const p of s.spieler) {
    const sucht = p.id === s.sucher;
    const [x, z] = punkte[sucht || !p.dabei ? 0 : k++];
    Object.assign(p, {
      x,
      z,
      w: 0, og:0, flug:null, drehung:0,
      form: sucht ? 0 : welten[n][5][k % 4],
      aus: !p.dabei,
      vx: 0,
      vz: 0,
      gold: 0,
      mut: 0,
      spur: 0,
      kette: 0,
      fenster: 0,
      serien: 0,
      faenge: 0,
      tricks: 0,
      boost: 0,
      schreck: 0,
      rutsch: 0,
      ente: 0,
      enten: 0,
      tanz: 0,
      schutz: 0,
      scan: 0,
      cd: {},
    });
  }
}
export function aktion(s, p, a, feld, wurfwinkel, maske, auswahl) {
  if (!p || !p.dabei || p.aus || !Object.hasOwn(dauer, a) || p.cd[a] > 0) return;
  const jagt = s.sucher === p.id;
  if (a === "quak") {
    if (!s.chaos || !jagt || s.phase !== "verstecken" || p.enten >= 3) return;
    p.cd.quak = dauer.quak;
    if (++p.enten === 3) p.punkte++;
    s.effekte.push({og:p.og,x:p.x,z:p.z,a,id:p.id,t:0.75,uid:++s.seq});
    return;
  }
  if (p.schreck > 0 || (p.ente && ["wechsel","geist","tausch"].includes(a))) return;
  if (a !== "tanz" && (s.phase === "platz" || s.phase === "ende" || (jagt && s.phase !== "jagd"))) return;
  if (
    (jagt && ["geist", "wechsel", "pfiff", "kopie", "tausch"].includes(a)) ||
    (!jagt && ["fang", "scan", "sprint", "spur"].includes(a))
  )
    return;
  if(p.flug && ["tunnel","tausch","kopie","sprung"].includes(a))return;
  if(a==="lift"||a==="keller"){
    if(p.cd.lift||p.cd.keller||(a==="keller" && (!feld.keller||p.og)))return;
    if(p.flug||p.rutsch||!amLift(ebene(feld,p),p))return;
    const ziel=a==="keller"?feld.keller:p.og?feld:feld.oben;
    if(!ziel.lift || !ziel.frei(ziel.lift.x,ziel.lift.z))return;
    Object.assign(p,ziel.lift,{vx:0,vz:0});
  }
  if(a==="sprung"){
    if(p.rutsch)return;
    sprungStart(s,p,feld);
    p.cd.sprung=dauer.sprung;
    return;
  }
  if(a==="drehen"){
    if(jagt||!p.form||p.ente)return;
    p.drehung=((p.drehung||0)+1)%4;
    p.cd.drehen=dauer.drehen;
    return;
  }
  if (a === "wechsel") {
    const d = welten[s.welt][5];
    if (maske!==undefined) {
      if (!Number.isInteger(maske) || !auswahl?.has(maske) || maske===p.form) return;
      p.form=maske;
    } else p.form = d[(d.indexOf(p.form) + 1) % 4];
  }
  if(a==="wechsel")p.drehung=0;
  if (s.chaos && a === "pfiff") {
    s.schalen = s.schalen.filter(b => b.von !== p.id);
    s.schalen.push({id:"b"+ ++s.seq, von:p.id, og:p.og, x:p.x, z:p.z, t:9, form:21, dabei:true});
  }
  if (a === "sprint") p.boost = 1.2;
  if (a === "kopie") {
    s.kopien.push({ id: "d" + ++s.seq, von: p.id, og:p.og, drehung:p.drehung, form: p.form, x: p.x, z: p.z, w: p.w, dabei: true, t: 5 });
  }
  if (a === "tausch") {
    const d = s.kopien.find((q) => q.von === p.id && q.t > 0 && !q.getauscht);
    if (!d || d.og!==p.og || !(ebene(feld,p)).frei(d.x, d.z)) return;
    [p.x, d.x] = [d.x, p.x];
    [p.z, d.z] = [d.z, p.z];
    [p.w, d.w] = [d.w, p.w];
    p.vx = p.vz = 0;
    d.getauscht = true;
    s.effekte.push({og:d.og, x:d.x, z:d.z, a:"portal", id:p.id, t:1, uid:++s.seq });
  }
  if (a === "spur") p.spur = 5;
  if (a === "geist") p.schutz = 3;
  if (a === "scan") p.scan = [4, 3, 1.8][s.level];
  if (a === "tanz") p.tanz = 2;
  if (a === "tunnel") {
    if(p.og)return;
    const tor = garten.find((t) => abstand(t, p) < 1.25);
    if (!tor) return;
    p.vx=p.vz=0;
    p.x = -tor.x;
    p.z = -tor.z;
  }
  if (a === "fang") {
    if (p.schreck > 0) return;
    const d = s.kopien.find((q) => q.t > 0 && abstand(p, q) < 1.6 && feld.blick(p, q));
    if (d) {
      p.schreck = 1.35;
      if (s.chaos) p.ente = 2.4;
      d.t = 0;
      const narr = s.spieler.find((q) => q.id === d.von);
      if (narr) { narr.punkte++; narr.tricks++; }
      a = "reingelegt";
    } else {
      const ziel = s.spieler
        .filter(
          (q) =>
            q.dabei &&
            !q.aus &&
            q !== p &&
            !q.schutz &&
            abstand(p, q) < [1.85, 1.55, 1.23][s.level] &&
            feld.blick(p, q),
        )
        .sort((a, b) => abstand(p, a) - abstand(p, b))[0];
      if (ziel) {
        ziel.aus = true;
        p.faenge++;
        s.effekte.push({og:ziel.og, x:ziel.x, z:ziel.z, a:"gefangen", id:ziel.id, t:1.1, uid:++s.seq });
        p.punkte += 2;
        a = "treffer";
      } else if (s.chaos && !p.cd.torte) {
        // Ein verfehlter Griff schleudert eine Sahnetorte in Blickrichtung.
        if (Number.isFinite(wurfwinkel)) p.w = wurfwinkel % (Math.PI*2);
        p.cd.torte = 4;
        s.torte = {id:"t"+ ++s.seq, og:p.og, x:p.x, z:p.z, w:p.w, t:0.85, form:22, dabei:true};
        s.effekte.push({og:p.og,x:p.x,z:p.z,a:"wurf",id:p.id,t:0.7,uid:++s.seq});
      } else if (s.level === 2) p.schreck = 0.65;
    }
  }
  const taste = ["treffer", "reingelegt"].includes(a) ? "fang" : a;
  p.cd[taste] = taste === "scan" ? [12, 18, 25][s.level] : dauer[taste];
  s.effekte.push({og:p.og, x:p.x, z: p.z, a, id: p.id, t: 1.1, uid: ++s.seq });
}
function party(s, feld, dt) {
  const j = s.spieler.find(p => p.id === s.sucher);
  if (!j?.dabei) return;
  s.schalen = s.schalen.filter(b => {
    b.t -= dt;
    if (b.t <= 0) return false;
    if (j.schreck || j.cd.sohle || b.t > 8.55 || abstand(j,b) > 0.61 || !feld.blick(j,b)) return true;
    j.rutsch = j.schreck = 0.92;
    j.cd.sohle = 3;
    j.boost = 0;
    const narr = s.spieler.find(p => p.id === b.von);
    if (narr) { narr.tricks++; narr.punkte++; }
    s.effekte.push({og:j.og,x:j.x,z:j.z,a:"rutsch",id:j.id,von:b.von,t:1.1,uid:++s.seq});
    return false;
  });
  const k = s.torte;
  if (!k) return;
  k.t -= dt;
  const x=k.x+Math.sin(k.w)*dt*7.6, z=k.z+Math.cos(k.w)*dt*7.6;
  const frei=(ebene(feld,k)).frei(x,z)&&!lauf(x,z);
  if (frei) { k.x=x; k.z=z; }
  const ziel=s.spieler.find(p=>p!==j && !p.aus && p.dabei && !p.schutz && abstand(p,k)<0.7 && feld.blick(k,p));
  if (!frei || k.t <= 0 || ziel) {
    if (ziel) ziel.ente=3.2;
    s.effekte.push({og:k.og,x:k.x,z:k.z,a:ziel?"sahne":"platsch",id:ziel?.id || j.id,t:1,uid:++s.seq});
    s.torte=null;
  }
}
// Kleine Teilschritte verhindern Durchspringen beim Sprinten und auf Eis.
// Bei Kontakt bleibt die Bewegung entlang der Wand erhalten.
function bewegen(feld,p,dx,dz,hilfe=false) {
  const basis=feld;
  if(basis.oben)feld={frei:(x,z)=>eintritt(p,x,z) && (ebene(basis,p)).laufen.frei(x,z)};
  const schritte=Math.ceil(Math.hypot(dx,dz)/.075);
  if (!schritte || !Number.isFinite(schritte)) return;
  dx/=schritte; dz/=schritte;
  for(let i=0;i<schritte;i++){
    if(basis.oben&&lauf(p.x,p.z))p.og=Number(Math.abs(p.z)>=3.5);
    if(feld.frei(p.x+dx,p.z+dz)){ p.x+=dx; p.z+=dz; continue; }
    // Streift der Daumen eine Ecke, zur freien Seite gleiten. Nur
    // seitlich ausweichen, wenn auch der Weg hinter der Kante frei ist.
    if(hilfe && !lauf(p.x,p.z)){
      const quer=Math.abs(dx)>Math.abs(dz);
      const vor=quer?dx:dz,seit=quer?dz:dx;
      const u=quer?p.x:p.z,v=quer?p.z:p.x;
      const rand=v-Math.round(v);
      const frei=(a,b)=>quer?feld.frei(a,b):feld.frei(b,a);
      const vorbei=b=>frei(u+vor,b)&&frei(u+Math.sign(vor)*.67,b);
      const spur=Math.abs(rand)>.31 && !vorbei(Math.round(v))
        ? Math.round(v)+Math.sign(rand) : Math.round(v);
      const d=spur-v;
      if(Math.abs(seit)<.6*Math.abs(vor) && d!==0 && (d*seit>=0 || Math.abs(seit)<.22*Math.abs(vor))){
        const schritt=Math.sign(d)*Math.min(Math.abs(d),Math.hypot(dx,dz));
        if(vorbei(spur)&&frei(u,v+schritt)){
          if(quer)p.z+=schritt;
          else p.x+=schritt;
          continue;
        }
      }
    }
    if(feld.frei(p.x+dx,p.z)) p.x+=dx;
    else p.vx=0;
    if(feld.frei(p.x,p.z+dz)) p.z+=dz;
    else p.vz=0;
  }
}
function trennen(feld,spieler,wartet) {
  for(let i=0;i<spieler.length;i++){
    const a=spieler[i];
    if(a.aus||!a.dabei) continue;
    for(let j=0;j<i;j++){
      const b=spieler[j];
      if(b.aus||!b.dabei||b.flug||a.flug) continue;
      if(feld.oben && (lauf(a.x,a.z)||lauf(b.x,b.z)))continue;
      const d=abstand(a,b);
      // Wer läuft, kann auch in einer Tür an einer anderen Figur vorbei.
      if(d>=.77 || Math.hypot(a.vx,a.vz)>.15 || Math.hypot(b.vx,b.vz)>.15) continue;
      const x=d?(a.x-b.x)/d:1,z=d?(a.z-b.z)/d:0;
      const k=(.77-d)/2;
      const freiA=a.id!==wartet && (ebene(feld,a)).frei(a.x+x*k,a.z+z*k);
      const freiB=b.id!==wartet && (ebene(feld,b)).frei(b.x-x*k,b.z-z*k);
      if(freiA) bewegen(feld,a,x*k*(freiB?1:2),z*k*(freiB?1:2));
      if(freiB) bewegen(feld,b,-x*k*(freiA?1:2),-z*k*(freiA?1:2));
    }
  }
}
export function tick(s, feld, steuer, dt) {
  if (s.phase === "ende") return;
  s.effekte = s.effekte.filter((e) => (e.t -= dt) > 0);
  const jagd = s.phase === "jagd";
  if (jagd) {
    if (s.chaos) party(s, feld, dt);
    // Im Training folgt ein akustischer Hinweis auf die letzte bekannte
    // Position. Bei wenig Restzeit werden die Abstände kürzer.
    if(s.pfiffIn>0 && (s.pfiffIn-=dt)<=0){
      const frei=s.spieler.filter(p=>p.dabei&&!p.aus&&!p.schutz&&p.id!==s.sucher);
      if(frei.length){
        const p=frei[s.pfiffNr++%frei.length];
        s.effekte.push({og:p.og,a:"signal",x:p.x,z:p.z,id:p.id,uid:++s.seq,t:1});
      }
      s.pfiffIn=s.zeit<=30 ? 9 : [16,20,24][s.level];
    }
    s.einsatz = Math.max(0, s.einsatz - dt);
    const puls = Math.floor((s.dauer - s.zeit + 13) / 23);
    if (s.chaos && puls > s.puls) {
      s.puls = puls;
      s.einsatz = 7;
      if (s.welt === hafen && !s.pfiffIn) {
        const versteckt = s.spieler.filter(p => p.dabei && !p.aus && !p.schutz && p.id !== s.sucher);
        const ziel = versteckt[(puls-1)%versteckt.length];
        if (ziel) s.effekte.push({og:ziel.og,a:"signal",x:ziel.x,z:ziel.z,id:ziel.id,uid:++s.seq,t:1});
      }
      if (s.welt === 9) for (const m of s.geld) m.weg = false;
      if (s.welt === 10)
        for (const p of s.spieler)
          if (p.form) {
            const f = welten[s.welt][5];
            p.form = f[(f.indexOf(p.form) + 1) % 4];
          }
    }
  }
  const event = jagd && s.einsatz > 0 ? s.welt : -1;
  if (s.kopien) {
    s.kopien = s.kopien.filter((d) => (d.t -= dt) > 0);
    for (const d of s.kopien) {
      if(d.warten>0){d.warten-=dt;continue;}
      if (s.chaos && d.t < 3.1 && !d.ente) {
        d.ente = true;
        s.effekte.push({og:d.og,x:d.x,z:d.z,a:"quak",id:d.von,t:0.9,uid:++s.seq});
      }
      const j = d.ente && s.spieler.find(p=>p.id===s.sucher);
      if (j && abstand(d,j)<3.4 && feld.blick(d,j)) d.w=Math.atan2(d.x-j.x,d.z-j.z);
      const x = d.x + Math.sin(d.w) * dt * 3,
        z = d.z + Math.cos(d.w) * dt * 3;
      if ((ebene(feld,d)).frei(x,z)&&!lauf(x,z)) {
        d.x = x;
        d.z = z;
      } else d.w += Math.PI / 2;
    }
  }
  for (const p of s.spieler) {
    if (!p.dabei || p.aus) continue;
    for (const k of ["tanz", "schutz", "scan", "boost", "schreck", "spur", "fenster", "ente", "rutsch"]) p[k] = Math.max(0, (p[k] || 0) - dt);
    if (!p.fenster) p.kette = 0;
    for (const k of Object.keys(p.cd)) p.cd[k] = Math.max(0, p.cd[k] - dt);
    if (s.phase === "verstecken" && p.id === s.sucher) continue;
    if(fliegen(s,p,dt))continue;
    if (p.rutsch) {
      const v = 7.2*p.rutsch*dt;
      bewegen(feld,p,Math.sin(p.w)*v,Math.cos(p.w)*v);
    }
    if (p.schreck) continue;
    let [dx, dz] = steuer.get(p.id) || [0, 0];
    if (event === 0) dx += Math.sin(s.zeit * 2.9) * 0.63;
    const gleiten = event === 7 || event === 3;
    const folge = 1 - Math.exp(-dt * (gleiten ? 3.3 : dx || dz ? 26 : 40));
    p.vx = (p.vx || 0) * (1 - folge) + dx * folge;
    p.vz = (p.vz || 0) * (1 - folge) + dz * folge;
    dx = p.vx;
    dz = p.vz;
    if (jagd) {
      for(const m of s.schaetze||[]) if(!m.weg && abstand(m,p)<.58){
        m.weg=true;
        p.punkte+=3;
        s.effekte.push({og:m.og,x:m.x,z:m.z,a:"schatz",wert:3,id:p.id,t:1,uid:++s.seq});
      }
      for (const m of s.geld)
        if (!m.weg && abstand(m, p) < 0.52) {
          m.weg = true;
          p.gold += event === 1 ? 2 : 1;
          p.punkte += event === 1 ? 2 : 1;
          // Drei Münzen mit höchstens fünf Sekunden Abstand ergeben eine Serie.
          const serie = ++p.kette === 3;
          const wert = (event === 1 ? 2 : 1) + (serie ? 2 : 0);
          if (serie) {
            p.serien++;
            p.punkte += 2;
            p.kette = 0;
          }
          p.fenster = serie ? 0 : 5;
          s.effekte.push({og:m.og, x:m.x, z:m.z, a:serie ? "serie" : "gold", wert, id:p.id, t:0.88, uid:++s.seq });
        }
      if (p.tanz && p.id !== s.sucher && !p.schutz && !p.cd.mut) {
        const j = s.spieler.find((q) => q.id === s.sucher);
        if (j && abstand(p, j) < 3.5 && feld.blick(p, j)) {
          p.cd.mut = 8;
          p.punkte += event === 6 ? 4 : 2;
          s.effekte.push({og:p.og, x:p.x, z: p.z, a: "mut", id: p.id, t: 1, uid: ++s.seq });
        }
      }
    }
    const l = Math.hypot(dx, dz),
      v = (dt * (p.boost ? 6.9 : event === 2 ? 5.8 : p.id === s.sucher ? 3.75 : 3.12)) / Math.max(1, l);
    if (l > 0.05) p.w = Math.atan2(dx, dz);
    bewegen(feld,p,dx*v,dz*v,!gleiten);
    if(feld.oben && lauf(p.x,p.z)) p.og=Number(Math.abs(p.z)>=3.5);
  }
  trennen(feld,s.spieler,s.phase==="verstecken" ? s.sucher : null);
  if (s.phase === "platz") return;
  if (!s.spieler.some((p) => p.id === s.sucher)) {
    s.torte = null;
    s.phase = "ende";
    s.sieg = "Sucher hat die Runde verlassen";
    return;
  }
  s.zeit -= dt;
  if (s.phase === "verstecken" && s.zeit <= 0) {
    s.phase = "jagd";
    s.zeit = s.dauer;
  }
  const frei = s.spieler.filter((p) => p.dabei && !p.aus && p.id !== s.sucher);
  if (s.zeit <= 0 || !frei.length) {
    s.torte = null;
    s.phase = "ende";
    s.zeit = 0;
    s.sieg = frei.length ? "Versteckte gewinnen" : "Sucher gewinnt";
    for (const p of frei) p.punkte += 3;
  }
}
// Kürzester freier Weg für die Trainingsgegner.
export function weg(f, p, q) {
  const start = [Math.round(p.x), Math.round(p.z)],
    liste = [start],
    besucht = new Set([String(start)]);
  for (const [x, z, erste] of liste) {
    if (x === Math.round(q.x) && z === Math.round(q.z)) return erste || [q.x, q.z];
    for (const [i, j] of [
      [1, 0],
      [0, 1],
      [-1, 0],
      [0, -1],
    ]) {
      const neu = [x + i, z + j];
      if (!besucht.has(String(neu)) && f.frei(...neu)) {
        besucht.add(String(neu));
        liste.push([...neu, erste || neu]);
      }
    }
  }
  return start;
}
