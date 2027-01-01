import {reise} from "./viertel.mjs?v=10";

const pi=Math.PI, paar=[-1,1], weiss=0xfff4df, eis=0x97efff, holz=0x9c5534,
  gold=0xffba32, dunkel=0x202038, blau=0x256595, rot=0xe94c44, gruen=0x379351;
function kreis(n,r,fn) {
  for(let i=0;i<n;i++) fn(r*Math.sin(2*pi*i/n),r*Math.cos(2*pi*i/n),i);
}
// Lokale Koordinaten für die Vorlagen. Dieselben Modelle dienen als Deckung
// und als Kostüm. Jeder Gegenstand passt in genau eine Zelle.
export function requisit(n,id,stil,formen) {
  const {box,rund,kegel,ball,ring}=formen,g=new THREE.Group();
  const farbe=parseInt(reise[n].farben[4].slice(1),16);
  const c=[farbe,0x22b4af,0xa563d4][stil], f=[weiss,gold,0xff96a5][stil];
  const b=(...a)=>box(g,...a), u=(...a)=>rund(g,...a), k=(...a)=>kegel(g,...a);
  const o=(a,x,y,z,w,h=w,d=w,r=0)=>ball(g,a,x,y,z,w,h,d,r);
  const r=(a,x,y,z,w,h=w)=>ring(g,a,x,y,z,w,h,.57);
  const rad=(a,x,y,z,w,h)=>u(a,x,y,z,w,h,w);
  const basis=(a,w=.72)=>rad(a,0,.08,0,w,.16);
  const mast=(h,a=holz)=>rad(a,0,h/2,0,.086,h);
  const deckel=(a,y,w)=>rad(a,0,y,0,w,.08);
  const griff=(y,w=.24)=>r(dunkel,0,y,0,w,.28);
  const augen=(y,z)=>{for(const d of paar)o(dunkel,.098*d,y,z,.055)};
  const rollen=()=>{for(const d of paar)for(const j of paar)u(dunkel,d*.33,.13,j*.265,.235,.12,.235,pi/2)};
  const kiste=(a,h=.64)=>{b(a,0,h/2,0,.79,h,.7);b(f,0,h,0,.85,.098,.756)};
  const stand=()=>{basis(dunkel);mast(.79,gold);deckel(weiss,.78,.86)};
  const glas=(h=.79)=>{rad(c,0,h/2,0,.47,h);deckel(f,h,.56);b(rot,.1,h+.16,0,.06,.39,.06,-.22)};
  const kristall=(a,x,y,z,w,h)=>{
    k(a,x,y+h*.28,z,w,h*.56,w);k(a,x,y-h*.22,z,w,h*.44,w,pi);
  };
  const kugeln=(a,y)=>kreis(5,.23,(x,z,i)=>o(i%2?f:a,x,y,z,.27));
  const dach=()=>{
    for(const d of paar)b(holz,d*.37,.89,-.24,.06,1.52,.06);
    for(let i=-2;i<=2;i++) b(i%2?c:f,i*.19,1.57,0,.196,.14,.94,0,.16);
  };
  const rundung=(y,a=c)=>{o(a,0,y,0,.79,.7,.75);deckel(f,y+.32,.53)};
  const name=reise[n].dinge[id];
  switch(name) {
    case "Liege":
      for(const d of paar)b(holz,0,.12,d*.3,.63,.24,.08);
      b(c,0,.26,0,.67,.16,.93);b(c,0,.52,-.31,.67,.65,.14,0,-.33);b(f,0,.71,-.16,.56,.19,.14);break;
    case "Eisbecher":
      stand();rad(c,0,.94,0,.45,.33);kugeln(0xe88895,1.15);o(weiss,0,1.25,0,.36);o(rot,0,1.46,0,.12);break;
    case "Surfbrett":
      basis(holz);o(c,0,.85,0,.57,1.72,.17);b(f,0,.84,.088,.09,1.41,.023);b(rot,0,.73,.1,.46,.14,.02,.34);break;
    case "Kühlbox":
      kiste(c,.51);griff(.62);b(dunkel,0,.47,.38,.19,.18,.045);break;
    case "Kaktus":
      rad(c,0,.22,0,.61,.44);deckel(f,.44,.68);o(gruen,0,.89,0,.35,1.09,.34);
      for(const d of paar)o(gruen,.23*d,.92+d*.1,0,.2,.55,.23,-.67*d);o(rot,0,1.45,0,.18);break;
    case "Wasserspiel":
      basis(c,.91);deckel(eis,.16,.83);mast(.71,weiss);deckel(c,.65,.64);deckel(eis,.7,.54);o(eis,0,.94,0,.17,.52,.17);break;
    case "Kleid":
      basis(dunkel);mast(1.5,gold);k(c,0,.67,0,.93,.93,.93);o(c,0,1.13,0,.52,.52,.38);deckel(f,.98,.39);o(gold,0,1.5,0,.18);break;
    case "Hutständer":
      basis(holz);mast(1.42);for(const d of paar){b(holz,d*.15,1+d*.21,0,.35,.07,.07);rad(c,d*.23,1.15+d*.21,0,.36,.22);rad(f,d*.23,1.05+d*.21,0,.52,.06)}break;
    case "Parfüm":
      stand();b(c,0,1.1,0,.52,.55,.32);b(weiss,0,1.09,.17,.28,.24,.02);rad(gold,0,1.43,0,.19,.18);o(f,0,1.58,0,.32,.19,.28);break;
    case "High Heel":
      stand();o(c,0,.91,.14,.43,.17,.58);b(c,0,1.1,-.13,.42,.12,.53,0,.78);b(gold,0,1.06,-.32,.087,.56,.085);b(c,0,1.33,-.27,.45,.19,.19);break;
    case "Geschenk":
      kiste(c);b(f,0,.35,0,.14,.75,.77);b(f,0,.35,0,.87,.75,.14);for(const d of paar)o(f,d*.14,.81,0,.34,.13,.2,d*.41);break;
    case "Spiegel":
      basis(c);mast(1);o(gold,0,1,0,.83,1.35,.16);o(eis,0,1,.04,.72,1.21,.12);b(weiss,0,1,.11,.05,.56,.01,-.49);break;
    case "Check-in":
      kiste(blau,.95);b(c,0,.83,0,.86,.16,.8);b(dunkel,0,1.19,-.15,.61,.36,.09);b(eis,0,1.2,-.1,.53,.28,.03);break;
    case "Rollkoffer":
      rollen();b(c,0,.61,0,.73,.94,.56);for(const d of paar)b(dunkel,d*.17,1.12,0,.05,.69,.06);
      b(f,0,1.45,0,.43,.08,.09);b(f,0,.54,.28,.56,.41,.07);break;
    case "Flugkiste":
      kiste(0x648399,.78);for(const d of paar)b(c,d*.27,.43,0,.1,.86,.78);b(weiss,0,.42,.36,.24,.2,.04);break;
    case "Radar":
      basis(dunkel);mast(.9,blau);u(f,0,.94,0,.92,.17,.92,0,1.08);o(c,0,1.05,.29,.18);break;
    case "Lotsenlicht":
      basis(dunkel);rad(gold,0,.43,0,.31,.72);deckel(dunkel,.8,.54);o(c,0,1,0,.43,.56,.43);deckel(f,1.29,.45);break;
    case "Ticketautomat":
      b(c,0,.73,0,.67,1.46,.55);b(dunkel,0,1,.29,.56,.52,.05);b(eis,0,1,.32,.48,.39,.04);b(dunkel,0,.49,.3,.38,.07,.05);break;
    case "Obstkorb":
      rad(holz,0,.22,0,.79,.4);deckel(f,.41,.86);kugeln(c,.57);o(rot,0,.7,0,.33);break;
    case "Brotregal":
      kiste(holz);for(let i=-2;i<=2;i++)o(i%2?gold:0xe28c32,i*.15,.87,0,.143,.88,.24,i*.1);b(c,0,.57,.38,.59,.14,.05);break;
    case "Marktstand":
      kiste(holz,.75);dach();kugeln(rot,.93);break;
    case "Waage":
      kiste(c,.48);rad(dunkel,0,.74,0,.14,.46);deckel(weiss,.98,.86);r(weiss,0,.47,.38,.42);b(rot,0,.5,.42,.046,.29,.04,.6);break;
    case "Blumenkübel":
      rad(holz,0,.32,0,.7,.64);deckel(f,.61,.79);kugeln(gruen,.79);kreis(6,.23,(x,z,i)=>o(i%2?rot:c,x,1+i*.04,z,.27));break;
    case "Honigtopf":
      basis(holz,.52);rundung(.42,gold);deckel(c,.81,.61);b(f,0,.42,.377,.42,.22,.04);break;
    case "Gepäckwagen":
      rollen();b(gold,0,.23,0,.86,.11,.66);for(const d of paar)b(gold,d*.4,.81,0,.05,1.16,.06);r(gold,0,1.36,0,.85,.43);
      for(let i=0;i<3;i++)b(i%2?c:holz,0,.41+i*.27,0,.72-i*.08,.26,.52);break;
    case "Pendeluhr":
      b(holz,0,.78,0,.56,1.56,.42);b(dunkel,0,.61,.23,.39,.87,.03);o(gold,0,.34,.27,.28,.28,.06);b(gold,0,.72,.27,.04,.72,.04);
      u(f,0,1.31,.24,.54,.08,.54,0,pi/2);b(dunkel,0,1.38,.29,.04,.22,.02,.46);break;
    case "Glocke":
      stand();deckel(dunkel,.89,.71);o(gold,0,.95,0,.62,.53,.62);o(c,0,1.27,0,.145);break;
    case "Kronleuchter":
      basis(dunkel);mast(1.43,gold);kreis(5,.31,(x,z)=>{b(gold,x/2,.92,z/2,.11+Math.abs(x),.06,.1+Math.abs(z));rad(f,x,1.1,z,.12,.36);o(gold,x,1.35,z,.1,.21,.1)});break;
    case "Tresor":
      kiste(dunkel,.84);b(0x64788d,0,.4,.36,.72,.7,.07);r(gold,0,.42,.43,.39);b(c,0,.42,.44,.44,.06,.03,.67);break;
    case "Samtstuhl":
      for(const d of paar)b(holz,d*.26,.22,0,.09,.44,.61);b(c,0,.51,0,.73,.21,.66);o(c,0,.95,-.28,.77,1.08,.19);o(gold,0,1,-.18,.11);break;
    case "Eisstand":
      kiste(c,.74);dach();for(const d of paar){k(gold,d*.2,.94,0,.21,.34,.21,pi);o(f,d*.2,1.14,0,.26)}break;
    case "Spielautomat":
      b(c,0,.75,0,.76,1.5,.65);b(dunkel,0,1.06,.34,.62,.54,.08);b(eis,0,1.05,.39,.46,.31,.03);b(f,0,.69,.37,.75,.08,.19);o(rot,-.2,.79,.4,.13);break;
    case "Ballons":
      basis(c);for(let i=-1;i<=1;i++){b(weiss,i*.12,.59,0,.02,1.2,.02,-.22*i);o([f,c,rot][i+1],i*.25,1.26-i*i*.21,0,.41,.57,.41)}break;
    case "Rettungsboje":
      basis(blau);rad(c,0,.58,0,.41,1);for(const y of [.43,.83])deckel(weiss,y,.43);k(c,0,1.31,0,.43,.57,.43);break;
    case "Zielscheibe":
      basis(holz);mast(1);for(let i=0;i<4;i++)u(i%2?f:rot,0,1,i*.034,.87-i*.21,.08,.87-i*.21,0,pi/2);break;
    case "Softeis":
      k(gold,0,.48,0,.71,.94,.71,pi);for(let j=0;j<4;j++)o(j%2?f:c,0,1+j*.16,0,.77-j*.15,.32,.77-j*.15);break;
    case "Amboss":
      rad(holz,0,.33,0,.69,.66);deckel(dunkel,.69,.73);b(0x536476,0,.88,0,.4,.38,.38);b(dunkel,0,1.1,0,.76,.18,.46);k(dunkel,.37,1.09,0,.24,.3,.28,-pi/2);break;
    case "Brunnen":
      rad(0x77727a,0,.29,0,.89,.58);deckel(eis,.59,.78);dach();b(holz,0,1.17,0,.87,.09,.09);rad(c,0,.89,0,.36,.34);break;
    case "Holzstoß":
      for(let i=0;i<3;i++)for(let j=0;j<3-i;j++){const x=(j-1+i*.5)*.28,y=.15+i*.25;u(holz,x,y,0,.29,.81,.29,0,pi/2);u(f,x,y,.41,.21,.02,.21,0,pi/2)}break;
    case "Bienenkorb":
      for(let i=0;i<6;i++)rad(i%2?gold:0xdd832b,0,.11+i*.17,0,.83-i*i*.021,.23);
      o(dunkel,0,.32,.4,.2,.26,.04);break;
    case "Feuerschale":
      basis(holz);rad(dunkel,0,.31,0,.49,.44);deckel(dunkel,.58,.91);kreis(5,.19,(x,z,i)=>k(i%2?gold:rot,x,.87,z,.37,.56+i*.065,.31));break;
    case "Wegweiser":
      mast(1.55);for(const d of paar){b(d>0?c:holz,0,1+d*.19,0,.69,.29,.13);k(gold,.34*d,1+d*.19,0,.37,.27,.14,-d*pi/2)}break;
    case "Iglu":
      o(weiss,0,.22,0,.95,.99,.95);o(blau,0,.17,.39,.41,.51,.24);r(eis,0,.22,.46,.54);break;
    case "Eiskristall":
      basis(blau);for(let i=-1;i<=1;i++)kristall(i?eis:f,i*.27,.62,0,.39,i?.94:1.59);break;
    case "Schlitten":
      for(const d of paar){b(blau,d*.28,.09,0,.075,.14,.86);b(holz,d*.28,.21,0,.068,.27,.54)}
      for(let i=-2;i<=2;i++)b(c,0,.38,i*.17,.8,.09,.15);b(f,0,.55,-.35,.77,.35,.1);break;
    case "Pinguin":
      o(dunkel,0,.58,0,.69,.98,.66);o(weiss,0,.55,.14,.55,.83,.48);o(dunkel,0,1.12,0,.6);augen(1.17,.29);
      for(const d of paar){o(weiss,d*.1,1.16,.25,.16);o(dunkel,d*.1,1.16,.33,.067);o(gold,d*.16,.08,.16,.29,.15,.38)}
      k(gold,0,1.04,.35,.14,.21,.15,0,pi/2);deckel(c,.9,.65);break;
    case "Kanister":
      b(c,0,.42,0,.73,.84,.54);griff(.86,.44);rad(dunkel,.25,.91,0,.18,.18);
      for(const d of paar)b(f,0,.39,.28,.06,.61,.03,d*.79);break;
    case "Heizfass":
      rad(dunkel,0,.47,0,.74,.94);for(let j=0;j<4;j++)deckel(j%2?gold:rot,.23+j*.17,.76);deckel(blau,.98,.83);break;
    case "Rover":
      rollen();b(f,0,.38,0,.73,.39,.89);b(c,0,.71,0,.46,.32,.52);b(dunkel,0,.72,.28,.4,.16,.1);rad(dunkel,.22,1,0,.04,.73);o(rot,.22,1.41,0,.12);break;
    case "Satellit":
      basis(dunkel);mast(1.1);o(f,0,1,0,.48);for(const d of paar){b(blau,d*.34,1,0,.29,.76,.07);for(let i=-1;i<2;i++)b(eis,d*.34,1+i*.19,.05,.3,.019,.02)}break;
    case "Sauerstoff":
      for(const d of paar){rad(f,d*.21,.57,0,.4,1.14);rad(c,d*.21,.88,0,.41,.29);rad(dunkel,d*.21,1.22,0,.18,.17)}
      b(0x768398,0,.35,0,.86,.17,.45);break;
    case "Marsstein":
      o(0xb45f3b,0,.32,0,.92,.76,.86);o(0x7e3c36,.13,.64,-.07,.66,.6,.7);kristall(c,-.27,.68,.14,.31,.92);break;
    case "Roboter":
      rollen();b(c,0,.58,0,.55,.67,.51);b(f,0,1.12,0,.79,.49,.62);b(dunkel,0,1.12,.31,.68,.29,.05);for(const d of paar)o(eis,d*.14,1.13,.35,.11);o(rot,0,1.46,0,.19);break;
    case "Solarfeld":
      basis(dunkel);mast(.94);for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)b(i?blau:0x4e68bc,i*.3,.97+j*.19,j*.21,.28,.044,.27,0,-.74);break;
    case "Kanone":
      b(holz,0,.35,0,.66,.38,.69);u(dunkel,0,.71,0,.42,.91,.42,0,1.19);u(0x141629,0,.91,.42,.26,.04,.26,0,1.19);
      for(const d of paar)u(holz,d*.36,.32,0,.62,.16,.62,pi/2);break;
    case "Steuerrad":
      basis(dunkel);mast(.96);r(holz,0,.93,0,.83);for(let i=0;i<4;i++)b(holz,0,.93,.04,.061,1,.07,i*pi/4);o(gold,0,.93,.1,.21);break;
    case "Fischkorb":
      rad(holz,0,.29,0,.86,.58);deckel(eis,.58,.89);for(let i=-1;i<=1;i++){o(i?blau:c,0,.68,i*.21,.52,.15,.19);k(f,.27,.68,i*.21,.2,.21,.15,pi/2)}break;
    case "Schädel":
      o(weiss,0,.52,0,.84,.78,.74);for(const d of paar)o(dunkel,d*.19,.53,.32,.22,.25,.09);
      for(let i=-2;i<=2;i++)b(weiss,i*.11,.16,.15,.1,.32,.33);deckel(c,.77,.74);break;
    case "Rumflasche":
      rad(gruen,0,.41,0,.56,.82);rad(f,0,.42,0,.57,.37);o(gruen,0,.8,0,.56,.42,.56);rad(gruen,0,1.07,0,.23,.46);rad(holz,0,1.32,0,.21,.1);break;
    case "Schatzkarte":
      stand();b(0xffd997,0,.88,0,.81,.05,.71);for(const d of paar){u(holz,d*.38,.91,0,.13,.79,.13,0,pi/2);b(rot,0,.92,0,.36,.02,.061).rotation.y=d*.78}break;
    case "Cupcake":
      rad(c,0,.29,0,.66,.58);kugeln(f,.65);o(f,0,.77,0,.64,.51,.64);o(rot,0,1.08,0,.21);break;
    case "Donut":
      basis(gold);r(0xe68f3a,0,.6,0,.99);r(c,0,.6,.1,.95);kreis(10,.34,(x,z,i)=>b(i%2?f:gold,x,.6+z,.19,.11,.038,.04,i));break;
    case "Torte":
      for(let i=0;i<3;i++){rad(i%2?c:f,0,.18+i*.34,0,.89-i*.2,.35);deckel(weiss,.33+i*.34,.92-i*.2)}o(rot,0,1.15,0,.21);break;
    case "Kaugummiautomat":
      rad(c,0,.3,0,.55,.6);o(eis,0,.95,0,.84);kugeln(rot,.87);deckel(c,1.33,.57);o(f,0,1.46,0,.18);b(dunkel,0,.29,.27,.22,.2,.05);break;
    case "Milchshake":
      glas(.96);deckel(weiss,.44,.49);o(weiss,0,1.02,0,.53,.21,.53);break;
    case "Praline":
      o(0x64322d,0,.42,0,.65,.72,.65);for(const d of paar)k(c,d*.36,.42,0,.37,.28,.4,d*pi/2);deckel(f,.74,.37);break;
    case "Drachenei":
      basis(holz,.85);o(c,0,.75,0,.74,1.18,.74);kreis(7,.36,(x,z)=>o(gold,x,.78,z,.13,.22,.13));o(f,0,1.29,0,.22);break;
    case "Runenstein":
      b(0x535575,0,.66,0,.71,1.31,.57);k(0x535575,0,1.47,0,.82,.37,.72);for(const d of paar)b(f,0,.74,.31,.08,.71,.04,d*.52);break;
    case "Kristall":
      basis(0x64407e);kristall(c,0,.85,0,.72,1.46);for(const d of paar)kristall(f,.29*d,.48,.17,.32,.63);break;
    case "Zauberbuch":
      for(let j=0;j<3;j++){b(j%2?c:holz,0,.11+j*.24,0,.78,.24,.66);b(f,0,.11+j*.24,.045,.73,.15,.64)}
      b(gold,0,.74,0,.29,.04,.29).rotation.y=.78;break;
    case "Laterne":
      basis(dunkel);mast(.92);deckel(holz,.86,.66);o(gold,0,1.13,0,.54,.64,.54);k(c,0,1.57,0,.87,.37,.87);break;
    case "Kessel":
      kreis(3,.176,(x,z)=>rad(holz,x,.148,z,.105,.296));rundung(.51,dunkel);deckel(c,.87,.64);for(const d of paar){r(gold,d*.37,.66,0,.24);o(c,d*.14,1.12+d*.1,0,.15)}break;
    default: throw Error("Unbekanntes Modell: "+name);
  }
  return g;
}
