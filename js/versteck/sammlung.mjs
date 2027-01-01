// Jedes Stück wird als Einrichtung und als bewegliche Tarnung verwendet.
const namen=[
 ["Ananasbrunnen","Frühstückswagen","Quallenaquarium"],
 ["Schneiderpuppe","Operngong","Bilderstaffelei"],
 ["Flugzeugturbine","Flugradar","Rollcontainer"],
 ["Melonenstand","Tomatenspalier","Eisbox"],null,
 ["Hau den Lukas","Flipper","Muschelperle"],
 ["Rüstungsständer","Königsthron","Grubenlore"],
 ["Schneefräse","Sterngucker","Eisblume"],
 ["Landekapsel","Pflanzkammer","Plasmaring"],
 ["Schiffsanker","Kapitänstisch","Pulverfass"],
 ["Macaron-Turm","Brauselimo","Schokobrunnen"],
 ["Steinlöwe","Mondharfe","Drachenschatz"],
 ["Gabelhubwagen","Leuchtfeuer","Schiffsschraube"]
];
const nacht=0x172638,silber=0xb3cbd0,weiss=0xfff6da,gold=0xffbb39,rot=0xc33743,blau=0x2c789c,
  wasser=0x37dfd5,blatt=0x39955c,lila=0x8359ca,rosa=0xfa86ac,holz=0x974e30,schoko=0x582f2a;
export function sammelstueck(n,og,{box,rund,ball,ring,kegel}){
  const g=new THREE.Group(),pi=Math.PI;
  const b=(...v)=>box(g,...v),r=(c,x,y,z,w,h,d=w)=>rund(g,c,x,y,z,w,h,d);
  const o=(c,x,y,z,w,h=w,d=w)=>ball(g,c,x,y,z,w,h,d);
  const k=(c,x,y,z,w,h,d=w)=>kegel(g,c,x,y,z,w,h,d);
  const rad=(c,x,y,z,w)=>ring(g,c,x,y,z,w,w,.18);
  const basis=(c=gold)=>{r(nacht,0,.06,0,.81,.12);r(c,0,.14,0,.74,.055)};
  const kranz=(m,f)=>{for(let j=0;j<m;j++){const a=j*2*pi/m;f(Math.sin(a),Math.cos(a),j,a)}};
  const wagen=()=>{for(const d of [-1,1])for(const e of [-1,1])o(nacht,d*.33,.11,e*.29,.17)};
  const strebe=(c,y,h,w=.072)=>r(c,0,y,0,w,h);
  switch(n*3+og){
    case 0:
      basis();strebe(silber,.38,.52,.21);r(gold,0,.59,0,.94,.14);r(wasser,0,.668,0,.88,.042);
      o(gold,0,.96,0,.49,.68,.49);
      kranz(7,(x,z)=>{o(blatt,x*.14,1.34,z*.14,.16,.44,.16);o(wasser,.37*x,.8,.37*z,.065,.23,.065)});break;
    case 1:
      wagen();for(const h of [.24,.88])b(holz,0,h,0,.96,.09,.75);
      for(const d of [-1,1])for(const e of [-1,1])r(gold,d*.42,.63,e*.32,.045,.93);
      r(weiss,0,.95,0,.64,.033);o(silber,0,.99,0,.58,.44,.58);o(gold,0,1.24,0,.093);
      for(let j=-1;j<=1;j++)o(0xfa9038,j*.19,.4,.19,.21);break;
    case 2:
      basis();b(blau,0,.79,-.26,.92,1.34,.19);b(0x168898,0,.8,-.152,.76,1.12,.02);
      for(const d of [-1,1]){b(gold,d*.43,.81,0,.06,1.32,.53);o(d===1?rosa:wasser,d*.18,.99+d*.14,.083,.39,.25,.39);
        for(let j=-1;j<=1;j++)r(weiss,d*.18+j*.085,.77+d*.14,.09,.024,.33-j*.051)}
      b(nacht,0,1.49,0,.98,.15,.59);break;
    case 3:
      basis();strebe(gold,.74,1.26);o(rosa,0,.96,0,.57,.71,.36);k(lila,0,.77,0,.83,.58);
      o(weiss,0,1.28,0,.76,.47,.42);r(gold,0,1.54,0,.17,.16);r(nacht,0,1.1,0,.51,.075,.38);break;
    case 4:
      for(const d of [-1,1]){b(holz,d*.435,.81,0,.08,1.53,.09);b(nacht,d*.435,.07,0,.1,.14,.54)}
      b(rot,0,1.57,0,.97,.12,.141);rund(g,gold,0,.92,0,.8,.11,.8,0,pi/2);rad(holz,0,.92,.069,.7);o(gold,0,.92,.121,.28,.28,.13);break;
    case 5:
      for(const d of [-1,1])b(holz,d*.24,.78,0,.074,1.63,.09,d*.19);
      b(gold,0,1.02,.07,.86,.86,.095);b(blau,0,1.02,.13,.762,.762,.04);o(weiss,.16,1.19,.16,.22,.22,.031);
      k(blatt,-.11,.84,.176,.52,.412,.046);b(holz,0,.56,.16,.93,.078,.14);break;
    case 6:
      b(nacht,0,.16,0,.72,.32,.6);rund(g,blau,0,.72,0,.93,.73,.93,0,pi/2);rad(silber,0,.72,.361,.97);
      for(let j=0;j<7;j++)b(nacht,0,.72,.36,.068,.69,.078,j*pi/7);
      o(silber,0,.72,.399,.23);break;
    case 7:
      basis();strebe(nacht,.72,1.23,.195);
      for(let j=0;j<5;j++)r(j%2?rot:weiss,0,.31+j*.16,0,.22,.14);
      const radar=b(blau,0,1.36,0,.97,.49,.18);radar.rotation.y=.43;
      for(let j=-2;j<=2;j++)b(wasser,j*.17,1.38,.11-j*.078,.02,.39,.04);
      o(rot,0,1.68,0,.12);break;
    case 8:
      wagen();b(silber,0,.7,0,.87,1,.78);b(nacht,0,.73,.4,.72,.74,.035);
      for(let j=0;j<6;j++)b(blau,0,.41+j*.13,.434,.68,.094,.057);
      b(gold,-.18,1.13,.409,.32,.084,.02);b(rot,.21,1.13,.412,.16,.086,.02);break;
    case 9:
      b(holz,0,.36,0,.86,.68,.64);for(let j=0;j<3;j++)b(0xd6975b,0,.2+j*.18,.344,.91,.14,.056);
      for(const x of [-.23,.23])for(const z of [-.15,.15])o(blatt,x,.81,z,.4);
      o(rot,0,1,.07,.43);rad(0x83cd53,0,1,.19,.412);break;
    case 10:
      b(holz,0,.27,0,.93,.47,.62);b(schoko,0,.52,0,.84,.067,.55);
      for(let j=-1;j<=1;j++){r(blatt,j*.28,.94,0,.04,1.31);
        for(let i=0;i<4;i++){o(blatt,j*.26,.71+i*.23,0,.37,.17,.19);o(rot,j*.29,.67+i*.231,.11,.163)}}
      break;
    case 11:
      b(blau,0,.4,0,.91,.75,.75);b(weiss,0,.76,0,.97,.13,.81);b(wasser,0,.834,0,.8,.035,.65);
      for(let i=0;i<3;i++)b(weiss,0,.39,.387,.055,.44,.04,i*pi/3);break;
    case 15:
      basis(rot);b(nacht,0,.93,0,.25,1.67,.24);b(rot,0,.92,.14,.1,1.51,.062);
      for(let j=0;j<7;j++)b(weiss,0,.45+j*.166,.18,.19,.028,.03);
      o(gold,0,1.77,0,.41,.36,.41);r(rot,0,.27,.26,.39,.21);break;
    case 16:
      b(lila,0,.65,-.29,.88,1.28,.22);b(nacht,0,1.055,-.15,.76,.33,.11);
      b(blau,0,.46,.04,.87,.71,.77);b(wasser,0,.83,.077,.81,.04,.71);
      for(let j=-1;j<=1;j++){o(rosa,j*.214,.892,0,.15);b(gold,j*.21,1.074,-.08,.12,.17,.037)}
      for(const d of [-1,1])b(rot,d*.14,.88,.31,.27,.058,.064,d*.37);break;
    case 17:
      basis();o(rosa,0,.35,0,.9,.29,.81);
      for(let j=-3;j<=3;j++)o(j%2?rosa:weiss,j*.109,.62,-.18,.22,.9-Math.abs(j)*.08,.19).rotation.z=-j*.19;
      o(weiss,0,.62,.103,.49);o(wasser,.08,.69,.308,.093);break;
    case 18:
      basis();strebe(holz,.75,1.26);o(silber,0,1,0,.62,.72,.45);
      for(const d of [-1,1])o(blau,d*.31,1.22,0,.3,.3,.47);
      o(silber,0,1.58,0,.48,.5,.48);b(nacht,0,1.58,.22,.34,.093,.056);o(rot,0,1.86,0,.13,.28,.33);break;
    case 19:
      b(holz,0,.34,0,.76,.64,.63);b(gold,0,1,-.27,.84,1.45,.18);
      b(rot,0,1,-.16,.67,1.28,.15);b(rot,0,.72,.046,.81,.16,.69);
      for(const d of [-1,1]){b(gold,d*.37,.83,.035,.12,.31,.79);o(gold,d*.36,1.79,-.26,.17)}
      k(gold,0,1.82,-.26,.32,.37);break;
    case 20:
      wagen();b(holz,0,.52,0,.87,.59,.66);for(const h of [.34,.78])b(silber,0,h,0,.93,.078,.72);
      kranz(6,(x,z,j)=>o(j%2?nacht:0x50505a,x*.276,.86,z*.182,.34,.38,.34));k(gold,.087,1.05,0,.24,.39);break;
    case 21:
      wagen();b(rot,0,.49,0,.77,.66,.59);b(nacht,0,.37,.32,.96,.53,.19);
      for(const d of [-1,1])rad(silber,d*.211,.36,.426,.4);
      r(rot,0,1,0,.22,.61);b(nacht,.1,1.33,0,.41,.21,.22);break;
    case 22:
      for(let j=-1;j<=1;j++)b(silber,j*.21,.48,j?0:-.23,.064,1.04,.068,j*.41);
      rund(g,blau,0,1.21,0,.37,1.05,.37,.65,0);rund(g,gold,-.28,1.58,0,.49,.14,.49,.65,0);
      o(nacht,.32,.79,0,.18);break;
    case 23:
      basis(wasser);for(let j=-3;j<=3;j++)k(j%2?0x82c4fa:weiss,j*.083,.68,0,.24,1.56-Math.abs(j)*.21).rotation.z=-j*.17;
      rad(wasser,0,.44,.11,.46);break;
    case 24:
      r(weiss,0,.81,0,.68,.94);k(rot,0,1.51,0,.69,.51);rad(blau,0,.98,.33,.352);
      for(const d of [-1,1])b(nacht,d*.316,.31,0,.12,.62,.16,d*.33);r(gold,0,.51,0,.72,.12);break;
    case 25:
      basis();r(wasser,0,.27,0,.75,.24);o(blatt,0,.84,0,.48,.8,.49);
      kranz(4,(x,z)=>r(silber,x*.35,.89,z*.35,.048,1.26));r(weiss,0,1.48,0,.79,.17);
      o(0x8bef50,0,1.03,0,.67,.21,.26);break;
    case 26:
      basis(lila);rad(lila,0,.83,0,1);rad(wasser,0,.83,.072,.74);o(rosa,0,.83,.086,.39);
      for(const d of [-1,1])b(silber,d*.307,.38,0,.11,.44,.21);break;
    case 27:
      basis();rad(nacht,0,1.43,0,.38);b(silber,0,.91,0,.137,1.04,.117);b(nacht,0,1.19,0,.72,.1,.12);
      for(const d of [-1,1]){b(nacht,d*.18,.5,0,.54,.12,.12,d*.61);k(gold,d*.37,.69,0,.21,.24)}break;
    case 28:
      b(holz,0,.42,0,.78,.83,.56);b(schoko,0,.88,0,.96,.09,.72);b(weiss,0,.94,0,.68,.03,.53,.09);
      for(let i=0;i<5;i++)o(rot,-.21+.1*i,.959,.1*Math.sin(i),.048);
      r(gold,.34,1.07,-.21,.13,.32);break;
    case 29:
      r(holz,0,.51,0,.82,1);for(const y of [.1,.35,.83,.97])r(nacht,0,y,0,.86,.068);
      b(weiss,0,.593,.41,.34,.31,.033);for(const d of [-1,1])b(rot,0,.59,.439,.048,.31,.023,d*.81);break;
    case 30:
      basis(rosa);for(let i=0;i<5;i++){const w=.83-.097*i,y=.28+i*.23;r([rosa,wasser,gold,rot,lila][i],0,y,0,w,.209);r(weiss,0,y,0,w+.014,.059)}
      o(rot,0,1.41,0,.21);break;
    case 31:
      r(rosa,0,.55,0,.61,1.05);r(weiss,0,1.08,0,.68,.082);b(rot,.14,1.34,0,.072,.56,.068,-.27);
      rad(wasser,0,.58,.3,.37);o(gold,-.17,1.14,0,.32);break;
    case 32:
      basis();for(let j=0;j<3;j++){const w=.89-.19*j;r(gold,0,.33+j*.37,0,w,.103);r(schoko,0,.51+j*.37,0,w-.119,.31)}
      o(schoko,0,1.32,0,.31);break;
    case 33:
      basis();o(0x7e9893,0,.66,0,.62,.86,.67);o(0x4a6c72,0,1.09,0,.87,.79,.73);o(silber,0,1.08,.23,.61,.57,.433);
      for(const d of [-1,1])o(gold,d*.144,1.14,.434,.085);o(nacht,0,.99,.471,.105);break;
    case 34:
      basis();rad(gold,0,.83,0,.94);o(lila,.19,1.09,.14,.48,.48,.19);
      for(let j=-2;j<=2;j++)b(wasser,j*.102,.85,.1,.018,.81,.016);o(weiss,0,1.54,0,.164);break;
    case 35:
      b(holz,0,.38,0,.87,.54,.68);b(gold,0,.68,0,.93,.083,.74);b(rot,0,.98,-.29,.9,.63,.11);
      kranz(7,(x,z,j)=>k([lila,wasser,gold][j%3],.29*x,.91,.213*z,.22,.53));
      b(gold,0,.416,.35,.17,.21,.072);break;
    case 36:
      wagen();for(const d of [-1,1])b(gold,d*.26,.18,.078,.19,.13,.89);
      b(gold,0,.29,-.28,.81,.41,.25);b(nacht,0,.85,-.26,.093,.98,.094);rad(nacht,0,1.38,-.27,.42);break;
    case 37:
      basis();r(rot,0,.56,0,.51,.91);r(weiss,0,.55,0,.519,.21);r(nacht,0,1.04,0,.7,.11);
      r(gold,0,1.29,0,.43,.45);k(rot,0,1.66,0,.78,.37);break;
    case 38:
      basis();strebe(nacht,.5,.81);kranz(5,(x,z,j,a)=>o(gold,x*.283,.929+z*.283,.052,.23,.48,.137).rotation.z=-a+.51);
      o(holz,0,.93,.16,.241);break;
  }
  return {modell:g,name:namen[n][og]};
}
