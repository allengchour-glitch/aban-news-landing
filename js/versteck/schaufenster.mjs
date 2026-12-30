import {kostuem} from "./viertel.mjs?v=13";
// Ausstellungsstücke und Verkleidungen benutzen dasselbe Modell.
const namen=["Fruchtcocktail","Nähmaschine","Modellflugzeug","Karottenkiste","Wählscheibentelefon","Badeente","Schwert im Stein","Thermoskanne","Marsmännchen","Piratenhut","Zuckerstange","Zaubertrank","Leuchtturm"];
const tafeln=["LAGUNA","MODESALON","FLUGCLUB","HOFLADEN","REZEPTION","ENTENBAD","RÜSTKAMMER","POLARBAR","BIOLABOR","KAPITÄN","ZUCKERBAR","ALCHEMIE","SEEWACHE"];
export function modell(n,{box,rund,ball,kegel}){
  const g=new THREE.Group(),pi=Math.PI,paar=[-1,1];
  const b=(...a)=>box(g,...a),r=(...a)=>rund(g,...a),o=(...a)=>ball(g,...a),k=(...a)=>kegel(g,...a);
  const gelb=0xffcc32,orange=0xff711e,rot=0xd83442,weiss=0xfff3cd,schwarz=0x172338,gruen=0x72dc49,blau=0x21baba,holz=0x90472c;
  const band=(c,y,w,h)=>r(c,0,y,0,w,h,w);
  switch(n){
    case 0:
      band(weiss,.07,.51,.11);band(blau,.25,.12,.35);
      o(orange,0,.6,0,.73,.65,.73);band(gelb,.79,.63,.1);
      r(weiss,-.16,.98,0,.055,.57,.055,.35);
      k(rot,-.25,1.21,0,.4,.2,.4);
      r(gruen,.27,.91,.1,.32,.065,.32,0,pi/2);break;
    case 1:
      b(holz,0,.1,0,.9,.2,.54);b(blau,.27,.43,0,.28,.56,.35);
      b(blau,-.03,.68,0,.75,.21,.35);b(blau,-.29,.54,0,.22,.26,.33);
      r(schwarz,-.28,.32,0,.038,.25,.038);r(rot,.14,.87,0,.15,.21,.15);
      r(gelb,.26,.46,.2,.2,.07,.2,0,pi/2);break;
    case 2:
      band(schwarz,.05,.49,.1);band(gelb,.27,.065,.47);
      o(weiss,0,.58,0,.26,.24,.86);b(rot,0,.59,.04,.89,.06,.23);
      b(blau,0,.75,-.3,.06,.28,.17,-.14);b(blau,0,.61,-.3,.43,.05,.12);
      o(blau,0,.66,.2,.2,.15,.25);
      for(const d of paar)r(schwarz,d*.25,.54,.07,.11,.28,.11,0,pi/2);break;
    case 3:
      for(const d of paar)for(const y of [.14,.4]){
        b(holz,0,y,d*.35,.9,.21,.09);b(holz,d*.4,y,0,.09,.21,.66);
      }
      for(let i=-1;i<=1;i++)for(const d of paar){
        k(orange,.24*i,.54,d*.16,.235,.52,.235,.13*i,pi);
        o(gruen,.27*i,.88,d*.16,.16,.27,.17,-i*.32);
      }break;
    case 4:
      b(rot,0,.19,0,.76,.38,.61);b(rot,0,.45,-.11,.6,.26,.38);
      r(gelb,0,.34,.28,.39,.1,.39,0,1.12);
      r(schwarz,0,.36,.34,.2,.08,.2,0,1.12);
      b(schwarz,0,.73,-.1,.85,.15,.18);
      for(const d of paar)r(schwarz,d*.32,.63,-.1,.26,.18,.26);break;
    case 5:
      o(gelb,0,.33,0,.85,.61,.79);o(gelb,0,.72,.14,.59,.58,.55);
      o(orange,0,.68,.37,.33,.13,.16);
      for(const d of paar){
        o(schwarz,d*.13,.8,.37,.069,.083,.068);
        o(orange,d*.35,.35,-.04,.18,.27,.46);
      }break;
    case 6:
      o(0x667993,0,.18,0,.89,.58,.81);b(0xc1edff,0,.65,0,.17,.76,.075);
      b(gelb,0,1,0,.57,.11,.15);band(holz,1.21,.11,.36);band(gelb,1.42,.19,.12);break;
    case 7:
      band(blau,.51,.56,1);band(schwarz,.09,.6,.15);band(weiss,1.03,.57,.12);
      band(rot,1.2,.49,.25);b(weiss,0,.57,.28,.31,.08,.04);b(weiss,0,.57,.28,.08,.31,.04);
      b(schwarz,.38,.6,0,.08,.53,.13);
      for(const y of [.35,.85])b(schwarz,.31,y,0,.2,.1,.13);break;
    case 8:
      band(schwarz,.12,.81,.23);band(blau,.25,.72,.07);
      o(gruen,0,.53,0,.4,.59,.4);o(gruen,0,.89,0,.75,.57,.54);
      for(const d of paar){
        o(schwarz,d*.16,.88,.21,.16,.23,.085,d*-.36);
        r(gruen,d*.19,1.18,0,.04,.31,.04,-d*.29);o(gelb,d*.24,1.34,0,.12,.12,.12);
      }break;
    case 9:
      band(holz,.23,.45,.46);band(gelb,.48,.86,.08);o(schwarz,0,.61,0,.82,.62,.72);
      o(weiss,0,.69,.35,.22,.21,.08);
      for(const d of paar)o(schwarz,d*.05,.7,.39,.05,.068,.03);break;
    case 10:
      band(0xdf64ac,.15,.64,.3);
      for(let i=0;i<12;i++){
        const a=(i-6)*pi/5;
        o(i%2?rot:weiss,i<6?-.21:-.21*Math.cos(a),i<6?.29+i*.13:1.07+.21*Math.sin(a),0,.21,.21,.21);
      }break;
    case 11:
      band(gelb,.07,.45,.14);o(0x9954ef,0,.48,0,.81,.83,.81);
      band(0x6c34b3,.93,.29,.37);band(gelb,1.1,.45,.13);band(holz,1.23,.28,.17);
      b(0x68ffe4,0,.48,.4,.21,.21,.045,pi/4);break;
    case 12:
      band(schwarz,.09,.72,.18);
      for(let i=0;i<4;i++)band(i%2?weiss:rot,.28+i*.2,.56-i*.05,.21);
      band(schwarz,1.1,.61,.09);band(gelb,1.27,.35,.29);
      k(rot,0,1.52,0,.59,.23,.59);break;
  }
  return {name:namen[n],modell:g};
}

// Kleine Schaufenster sitzen direkt an der Außenwand, außerhalb der Wege.
export function auslagen(g,n,a,werkzeug,schild){
  const {box,ball}=werkzeug;
  for(const d of [-1,1]){
    const laden=new THREE.Group();
    laden.position.set(d*(a-4),0,-a+.52);
    const c=[0x118a83,0x9452bf,0x286193,0x39833e,0x872044,0x168998,0x8a462e,0x286291,0x41397b,0x953d32,0xe35e9a,0x5d3397,0x126c87][n];
    const b=(...v)=>box(laden,...v);
    b(c,0,1.39,0,3.1,2.78,.1);
    b(0x16283e,0,1.35,.07,2.85,2.12,.1);
    b(0xb16a3b,0,.38,.16,3.16,.72,.53);
    b(0xffc459,0,.76,.19,3.21,.085,.61);
    for(let i=-1;i<=1;i++){
      const ding=modell(n,werkzeug).modell;
      ding.position.set(i*.94,.81,.3);ding.scale.setScalar(.78);
      ding.traverse(o=>{if(o.isMesh)o.userData.maske=kostuem({typ:-31});});
      laden.add(ding);
    }
    for(let i=-4;i<=4;i++){
      b(i%2?0xffe8b1:c,i*.36,2.37,.21,.36,.16,.63,0,.17);
      ball(laden,0xffd981,i*.36,2.23,.49,.12,.12,.12);
    }
    schild(laden,tafeln[n],"#ffb83c",0,2.85,.11,2.93,.73);
    laden.traverse(o=>{if(o.isMesh)o.userData.ufer=0});
    g.add(laden);
  }
}
