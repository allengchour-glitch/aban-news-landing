// Drei zusätzliche Tarnungen pro Welt auf vorhandenen Stellplätzen.
const sets=[
  [0,1,2],[3,4,5],[6,7,8],[9,0,10],[11,3,0,13,14],[2,9,4],[10,11,12],
  [7,8,12],[8,7,6],[12,1,11],[9,4,2],[5,10,3],[1,6,12]
];
const namen=["Orangenbaum","Flaschenpost","Papagei","Grammophon","Rosenstrauß","Mondlampe",
  "Reisetruhe","Funkgerät","Mini-Rakete","Macarons","Fliegenpilze","Teewagen","Schiffslaterne","Empfangsglocke","Schlüsselbrett"];

export function fundstueck(n,id,{box,rund,kegel,ball,ring}){
  const g=new THREE.Group(), typ=sets[n][id], paar=[-1,1];
  const b=(...a)=>box(g,...a), u=(...a)=>rund(g,...a), o=(c,x,y,z,w,h=w,d=w)=>ball(g,c,x,y,z,w,h,d);
  const k=(...a)=>kegel(g,...a), r=(...a)=>ring(g,...a);
  const gold=0xf3ad42, weiss=0xfff1d2, rot=0xe74450, blau=0x256780, gruen=0x18846a,
    licht=0xffdf77, rosa=0xf58caf, holz=0x9b4934, nacht=0x272039, pi=Math.PI;
  const teller=(c,y,w,h=.08)=>u(c,0,y,0,w,h,w);
  const topf=()=>{teller(holz,.19,.54,.38);teller(gold,.35,.61);teller(nacht,.4,.5,.035)};
  const band=(c,y,w)=>teller(c,y,w,.045);
  switch(typ){
    case 13:
    case 14:
      b(0x632e32,0,.47,0,.994,.94,.72);
      b(gold,0,.13,0,.998,.06,.77);b(gold,0,.9,0,.998,.07,.8);
      b(0x303048,0,1,0,.998,.14,.85);
      for(const d of paar)b(gold,d*.34,.51,.37,.036,.66,.04);
      b(gold,0,.53,.372,.19,.19,.032,pi/4);
      if(typ===13){
        u(nacht,-.19,1.09,.12,.35,.05,.35);
        o(gold,-.19,1.15,.12,.29,.19,.29);o(weiss,-.19,1.265,.12,.065);
        b(rot,.2,1.095,0,.32,.05,.41);b(weiss,.2,1.128,0,.29,.022,.37);
        for(let i=-1;i<2;i++)b(holz,.18,1.142,i*.07,.19,.009,.013);
      }else{
        b(holz,0,1.38,-.27,.84,.64,.12);
        for(const x of [-.25,0,.25]){
          b(nacht,x,1.39,-.19,.209,.49,.054);
          r(gold,x,1.5,-.15,.106,.106,.29);b(gold,x,1.38,-.15,.033,.17,.04);
          b(licht,x+.024,1.31,-.15,.075,.038,.042);
        }
      }
      break;
    case 0:
      topf();teller(holz,.69,.1,.61);
      o(gruen,0,1,0,.83,.73,.81);o(0x71bc55,-.09,1.26,0,.57,.41,.6);
      for(let i=0;i<6;i++)o(0xff891f,.34*Math.cos(i*1.05),1.04+.11*(-1)**i,.34*Math.sin(i*1.05),.19);break;
    case 1:
      teller(holz,.1,.7,.2);band(gold,.16,.72);
      o(0x209899,0,.53,0,.61,.79,.61);teller(gruen,.92,.24,.35);
      teller(holz,1.12,.19,.16);band(gold,1.04,.32);b(weiss,0,.57,.29,.32,.27,.046);o(rot,0,.58,.32,.1);break;
    case 2:
      teller(blau,.07,.69,.14);teller(holz,.36,.1,.6);b(gold,0,.62,0,.78,.09,.1);
      o(rot,0,.93,0,.48,.62,.48);o(rot,0,1.28,.06,.51);
      for(const d of paar){o(blau,d*.24,.94,-.04,.18,.46,.33);o(weiss,d*.135,1.31,.24,.16);o(nacht,d*.135,1.31,.31,.074)}
      k(gold,0,1.19,.34,.19,.25,.23,0,pi);break;
    case 3:
      b(holz,0,.2,0,.77,.4,.71);b(gold,0,.32,0,.79,.06,.73);
      teller(nacht,.435,.6);band(rot,.48,.17);u(gold,-.28,.72,-.25,.07,.64,.07);
      k(gold,-.08,1,0,.71,.65,.71,0,-2.16);o(holz,-.08,1.18,.28,.55,.47,.14);break;
    case 4:
      o(blau,0,.36,0,.6,.73,.6);teller(blau,.7,.33,.36);band(gold,.87,.41);
      for(let i=0;i<6;i++){const x=.245*Math.cos(i*1.05),z=.245*Math.sin(i*1.05);
        o(gruen,x,.94,z,.29,.19,.29);o(i%2?rot:rosa,x,1.09,z,.28);o(weiss,x,1.2,z,.109)}
      o(rosa,0,1.23,0,.32);break;
    case 5:
      teller(nacht,.12,.68,.24);band(gold,.21,.7);teller(gold,.45,.09,.54);
      r(gold,0,1,0,.87,.87,.57);o(licht,0,1,0,.53);o(weiss,-.09,1.12,.19,.09);break;
    case 6:
      for(let i=0;i<2;i++){
        const y=.22+i*.41;b(i?holz:blau,0,y,0,.83,.4,.66);
        for(const d of paar)b(gold,d*.26,y,0,.065,.418,.68);
        b(nacht,0,y,.35,.25,.08,.08);
      }r(holz,0,.86,0,.29,.27,.5);break;
    case 7:
      b(blau,0,.37,0,.81,.74,.56);b(nacht,0,.57,.28,.69,.19,.05);
      b(licht,0,.57,.31,.5,.044,.02);u(weiss,.29,1,0,.044,.69,.044,-.16);
      for(const d of paar)u(d>0?gold:nacht,.19*d,.24,.29,.27,.08,.27,0,pi/2);break;
    case 8:
      teller(weiss,.7,.47,.91);k(rot,0,1.35,0,.48,.43,.48);band(blau,.44,.5);
      for(const d of paar)k(rot,d*.29,.27,0,.32,.54,.33);
      u(blau,0,.84,.22,.27,.09,.27,0,pi/2);break;
    case 9:
      teller(weiss,.07,.85,.14);
      [rosa,0x7dcfad,gold,rot].forEach((c,i)=>{
        const y=.29+i*.3;teller(weiss,y,.57,.091);for(const d of paar)teller(c,y+d*.094,.63,.117)
      });o(rot,0,1.39,0,.18);break;
    case 10:
      teller(gruen,.08,.88,.16);
      for(const d of paar){const x=d*.18,h=d>0?.53:.85;
        u(weiss,x,h/2,0,.2,h,.2);o(rot,x,h,0,.53,.36,.53);
        for(const j of paar)o(weiss,x+.12*j,h+.12,.095,.096)
      }break;
    case 11:
      for(const d of paar){b(gold,d*.36,.5,0,.055,.86,.055);
        for(const j of paar)o(nacht,d*.32,.12,j*.25,.2)}
      for(const y of [.25,.82])b(holz,0,y,0,.84,.09,.71);
      o(weiss,-.12,1.03,0,.4,.36,.4);r(gold,-.31,1.03,0,.23,.22,.4);
      u(gold,-.12,1.22,0,.2,.06,.2);u(weiss,.24,.96,.15,.22,.2,.22);break;
    case 12:
      teller(blau,.12,.69,.24);teller(licht,.62,.43,.79);
      for(const d of paar)u(holz,d*.27,.6,0,.07,.8,.07);
      band(gold,.93,.62);k(blau,0,1.09,0,.8,.34,.8);r(gold,0,1.32,0,.25,.28,.56);break;
  }
  return {modell:g,name:namen[typ]};
}
