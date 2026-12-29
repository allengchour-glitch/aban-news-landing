import {bereiche} from "./hotel.mjs?v=20";
import {schild} from "./werft.mjs?v=8";
const gold=0xf6b955,holz=0x783e34,dunkel=0x201c32,elfenbein=0xffefcf,rot=0xbe324b,
  jade=0x16837c,chrom=0xbad9dd,glas=0x32749a,licht=0xffdf83,pi=Math.PI;
const namen=["Dinner für zwei","Gasherd","Spüle","Klavier","Cocktailbar","Himmelbett","Leselampe",
  "Badewanne","Waschtisch","Sonnenschirm","Terrassenbaum","Waschmaschine","Heizkessel","Ventil",
  "Weinregal","Eichenfass","Aktenschrank"];
export function inventar(typ,{box,rund,kegel,ball,ring}){
  const g=new THREE.Group(),i=-32-typ;
  const b=(...v)=>box(g,...v),r=(...v)=>rund(g,...v),o=(...v)=>ball(g,...v),paar=[-1,1];
  const rad=(c,x,y,z,d)=>ring(g,c,x,y,z,d,d,.13);
  const flasche=(x,y,z,c)=>{
    r(c,x,y+.11,z,.105,.22,.105);r(c,x,y+.25,z,.047,.11,.047);
    r(elfenbein,x,y+.11,z,.108,.072,.108);
  };
  if(i===0){
    r(holz,0,.3,0,.13,.6,.13);r(gold,0,.055,0,.5,.08,.5);
    r(rot,0,.57,0,.86,.23,.86);r(elfenbein,0,.69,0,.89,.046,.89);
    for(const d of paar){
      r(gold,d*.26,.725,0,.22,.018,.22);r(0xffffff,d*.26,.74,0,.18,.018,.18);
      b(jade,d*.26,.76,0,.07,.019,.15,.08);
      r(chrom,d*.24,.79,-.2,.077,.13,.077);
    }
    r(gold,0,.87,0,.065,.32,.065);o(licht,0,1.066,0,.068,.14,.066);
  }else if(i===1||i===2){
    b(i===1?dunkel:jade,0,.42,0,.91,.83,.77);
    b(chrom,0,.85,0,.95,.07,.81);
    if(i===1){
      b(glas,0,.39,.39,.72,.41,.029);b(chrom,0,.61,.43,.73,.041,.069);
      for(const d of paar){
        r(dunkel,d*.22,.9,0,.36,.037,.36);
        for(const a of paar)o(rot,d*.22+a*.084,.75,.406,.067,.067,.067);
      }
      r(0xc76d34,-.22,1.04,0,.32,.28,.32);r(chrom,-.22,1.19,0,.35,.04,.35);
      o(dunkel,-.22,1.24,0,.09,.09,.09);
    }else{
      b(glas,-.1,.89,0,.54,.02,.51);
      r(chrom,-.1,1.045,-.3,.055,.35,.055);b(chrom,-.1,1.21,-.17,.056,.055,.3);
      for(let j=0;j<4;j++)r(elfenbein,.31,.9+j*.045,0,.25,.034,.25);
      for(const d of paar)b(gold,d*.09,.55,.42,.042,.2,.05);
    }
  }else if(i===3){
    b(dunkel,0,.7,-.11,.97,1.23,.61);b(gold,0,1.31,-.11,.99,.05,.65);
    b(holz,0,.64,.23,.98,.13,.34);
    for(let j=-7;j<=7;j++){
      b(elfenbein,j*.061,.731,.25,.055,.061,.25);
      if(j%3)b(dunkel,j*.061+.027,.77,.2,.034,.056,.13);
    }
    b(elfenbein,0,1,.206,.42,.33,.025);
    for(let j=0;j<4;j++)b(dunkel,0,.93+j*.045,.226,.32,.011,.016);
    for(const d of paar)b(gold,d*.12,.11,.26,.09,.05,.23);
  }else if(i===4||i===14){
    b(holz,0,.87,-.1,.95,1.73,.61);
    for(let j=0;j<3;j++){
      const y=.29+j*.46;
      b(dunkel,0,y+.2,.211,.84,.39,.046);
      b(gold,0,y,.26,.93,.046,.25);
      for(let l=-2;l<=2;l++)flasche(l*.158,y+.025,.287,i===14?0x424135:[jade,rot,glas][(l+j+2)%3]);
    }
    if(i===4)b(chrom,0,.75,.36,.95,.075,.23);
  }else if(i===5){
    b(holz,0,.19,0,.91,.38,.99);b(elfenbein,0,.45,0,.92,.19,.99);
    b(jade,0,.57,.17,.94,.1,.65);b(gold,0,.625,.32,.945,.033,.064);
    b(holz,0,.72,-.45,.96,.82,.107);b(rot,0,.83,-.389,.81,.48,.066);
    for(const d of paar){
      o(0xffffff,d*.215,.62,-.252,.43,.18,.27);
      for(const a of paar){
        r(gold,d*.439,1,a*.45,.045,1.91,.045);
        o(gold,d*.439,1.98,a*.45,.096,.096,.096);
      }
      b(jade,d*.432,1.81,0,.075,.19,.94);
      b(jade,0,1.81,d*.45,.94,.19,.07);
    }
  }else if(i===6){
    b(holz,0,.31,0,.63,.59,.58);b(gold,0,.62,0,.69,.054,.62);
    for(const d of paar){b(0x9b5640,0,.32+d*.14,.296,.54,.237,.042);o(gold,0,.32+d*.14,.34,.08,.08,.07)}
    r(gold,0,.88,0,.052,.55,.052);
    kegel(g,licht,0,1.29,0,.57,.47,.57);r(elfenbein,0,1.38,0,.29,.18,.29);
  }else if(i===7||i===8){
    if(i===8){
      b(jade,0,.37,0,.85,.72,.59);b(gold,0,1.34,-.35,.8,1.08,.07);
      b(0x8bcfea,0,1.34,-.305,.73,1,.034);b(elfenbein,0,.78,0,.95,.12,.68);
      o(chrom,0,.84,0,.56,.19,.44);flasche(.34,.84,.13,rot);
    }else{
      for(const d of paar)for(const a of paar)o(gold,d*.3,.11,a*.21,.15,.24,.15);
      o(0xffffff,0,.35,0,1,.51,.78);o(0x67ddea,0,.54,0,.83,.18,.61);
      for(let j=0;j<7;j++)o(elfenbein,.24*Math.sin(j*4),.627,.19*Math.cos(j),.112,.119,.118);
      o(0xffc324,.19,.69,.12,.21,.14,.17);o(gold,.13,.78,.12,.12,.12,.12);
      b(rot,.069,.767,.126,.077,.03,.069);
    }
    r(gold,-.28,.82,-.29,.048,.61,.048);b(gold,-.28,1.12,-.19,.049,.05,.23);
  }else if(i===9){
    r(elfenbein,0,.1,0,.43,.2,.43);r(holz,0,.95,0,.063,1.79,.063);
    for(let j=0;j<3;j++)kegel(g,[jade,elfenbein,jade][j],0,1.64+j*.102,0,1.11-.31*j,.56-.1*j,1.11-.31*j);
    o(gold,0,1.99,0,.102,.16,.102);
  }else if(i===10){
    r(0xca6544,0,.25,0,.54,.5,.54);r(elfenbein,0,.48,0,.59,.08,.59);
    r(holz,0,.81,0,.11,.7,.11);o(0x258453,0,1.34,0,.84,.83,.84);
    for(let j=0;j<8;j++)o(0xff8526,.39*Math.cos(j*2.4),1.23+(j%3)*.11,.39*Math.sin(j*2.4),.13,.13,.13);
  }else if(i===11){
    b(chrom,0,.51,0,.9,1,.83);b(elfenbein,0,.86,.422,.89,.25,.03);
    b(dunkel,.18,.87,.451,.32,.115,.026);b(jade,.18,.87,.469,.21,.066,.014);
    o(rot,-.3,.854,.45,.116,.116,.071);
    rad(dunkel,0,.411,.43,.62);o(glas,0,.41,.423,.49,.49,.09);
    for(let j=0;j<3;j++)b(j%2?jade:elfenbein,0,1.05+j*.087,0,.67,.081,.44);
  }else if(i===12||i===13){
    r(i===12?0x385164:holz,0,.86,0,i===12?.9:.28,1.72,i===12?.9:.28);
    for(const y of [.16,.41,1.42,1.66])r(chrom,0,y,0,i===12?.96:.35,.077,i===12?.96:.35);
    if(i===12){o(elfenbein,0,1.08,.45,.38,.38,.074);b(rot,.043,1.12,.501,.029,.17,.017,-.61)}
    else {rad(rot,0,.91,.27,.73);for(let j=0;j<3;j++)b(rot,0,.91,.27,.62,.052,.06,j*pi/3)}
  }else if(i===15){
    r(holz,0,.49,0,.793,.98,.793);for(const y of [.09,.26,.76,.93])r(dunkel,0,y,0,.84,.062,.84);
    o(gold,0,.43,.432,.11,.11,.12);
  }else{
    b(0x3c524e,0,.78,0,.86,1.56,.72);
    for(let j=0;j<4;j++){
      const y=.22+j*.365;
      b(0x587168,0,y,.378,.79,.318,.068);b(elfenbein,0,y+.05,.418,.27,.102,.022);
      b(dunkel,0,y-.072,.45,.29,.046,.075);
    }
  }
  return {modell:g,name:namen[i]};
}

// Große Fenster zur Stadt, niedrige Brüstung an der Dachterrasse,
// Leitungen im Keller. Alle Wandteile werden mit der Kamera abgesenkt.
export function hotelwand(g,r,og,{box,rund,ball}){
  return (x,z,typ)=>{
    const quer=typ===-17||typ===-1&&Math.abs(z)===r;
    const i=quer?x:z;
    const a=(c,y,w,h,t)=>box(g,c,x,y,z,quer?w:t,h,quer?t:w);
    const aussen=typ===-1;
    const balkon=og===1&&aussen&&z< -5;
    const farbe=[0x802b47,0x256263,0x354454][og];
    const rand=[0x321831,0x112c3b,0x1b2730][og];
    const h=balkon?.73:aussen?4.4:2.66;
    a(farbe,h/2,1,h,.89);a(rand,.36,1,.72,.96);
    a(gold,.73,1,.043,1);a(og===2?chrom:gold,h-.08,1,.11,1.01);
    if(balkon){
      if(i%3===0){a(holz,.94,.11,.53,.11);ball(g,licht,x,1.18,z,.2,.2,.2)}
      return true;
    }
    if(og===2){
      for(const d of [-1,1]){
        const y=1.79+d*.16;
        a(d===1?0xbb5845:0x5685a1,y,1,.18,1.06);
        if(i%2)a(chrom,y,.092,.224,1.08);
      }
      if(i%3===0)a(licht,2.31,.62,.125,1.04);
      a(rand,1.11,.85,.41,.934);
      for(let j=0;j<3;j++)a(chrom,.98+j*.114,.63,.034,.96);
    }else if(aussen&&i%4!==0){
      a(0x142747,2.33,.951,2.98,.93);
      for(let j=0;j<4;j++)a([0x2e3558,0x484067,0x343558,0x23284c][j],1.28+j*.71,.846,.698,.951);
      a(gold,2.33,.044,2.98,.974);a(gold,2.32,1,.047,.98);a(elfenbein,.88,.97,.088,1.12);
      for(const d of [-1,1]){
        const u=x+(quer?d*.42:0),v=z+(quer?0:d*.42);
        box(g,og?0x56a697:rot,u,2.36,v,quer?.133:1,3.1,quer?1:.133);
        box(g,gold,u,1.96,v,quer?.162:1.024,.102,quer?1.024:.162);
      }
    }else if(i%3===0){
      a(rand,1.57,.369,1.53,.96);a(gold,1.46,.06,.85,1.046);
      a(licht,1.78,.27,.44,1.127);a(gold,1.54,.33,.075,1.14);
    }else{
      a(gold,1.61,.765,1.22,.926);a(elfenbein,1.61,.715,1.164,.942);
      a(i%2?0x2c5380:0x984351,1.61,.613,1.062,.964);
      a(0x193749,1.33,.617,.54,.987);
      for(const d of [-1,1]){
        const u=x+(quer?0:d*.5),v=z+(quer?d*.5:0);
        ball(g,licht,u,1.83,v,.31,.31,.31);
        for(let j=0;j<3;j++)box(g,0xf6a05b,u,1.31+j*.095,v,quer?.316-j*.06:.05,.032,quer?.05:.316-j*.06);
      }
    }
    return true;
  };
}
export function hoteldekor(g,r,og,{box,rund,ball}){
  for(let i=0;i<4;i++){
    const seite=new THREE.Group();
    seite.rotation.y=pi*i/2;g.add(seite);
    const name=bereiche[og][i].toUpperCase();
    const y=og===1&&i===0?2.39:3.1;
    const z=-r+.57;
    for(const d of [-1,1]){
      rund(seite,0x482b38,d*1.94,y/2,z,.22,y,.22);
      for(const h of [.19,.45,y-.48,y+.48])rund(seite,gold,d*1.94,h,z,.29,.09,.29);
      ball(seite,licht,d*1.94,y+.68,z,.25,.33,.25);
    }
    box(seite,gold,0,y,z,3.9,1.06,.128);
    schild(seite,name,"#fbbb51",0,y,z+.08,3.81,.945);
    if(og===1 && i===0)for(let j=-r+1;j<r;j++){
      const h=2.59+.019*(j%6)**2;
      box(seite,dunkel,j,h,z,1.01,.027,.028);
      ball(seite,j%3?licht:0xff8159,j,h-.12,z,.137,.234,.14);
    }
    // Nachbarhäuser liegen hinter der Balustrade. Die Fenster folgen
    // einem festen Muster, damit der Blick von beiden Handys übereinstimmt.
    if(og!==2){
      for(let j=-5;j<=5;j++){
        const index=(i+1)*23+j*11;
        const x=j*3.6,z=-r-4-(index&3),h=3.9+2.7*Math.sin(index*.41)+Math.abs(j)*.48;
        const c=[0x302646,0x292d53,0x463050][Math.abs(index)%3];
        box(seite,c,x,h/2-1.8,z,3.25,h+3.6,3);
        box(seite,0x171930,x,h,z,3.32,.19,3.11);
        if(!(j%3)){
          box(seite,c,x,h+.37,z,1.87,.74,1.88);
          rund(seite,dunkel,x,h+1.42,z,.047,1.47,.047);
          ball(seite,rot,x,h+2.18,z,.13,.13,.13);
        }
        for(let v=0;v<9;v++)for(let u=-2;u<=2;u++){
          const k=Math.abs(71*u+v*137+index);
          if(k%7<3)continue;
          box(seite,k%3?0xffce79:0x83c7ef,x+u*.53,h-.49-v*.704,z+1.51,.29,.395,.035);
        }
      }
    }else{
      box(seite,0x182230,0,2.77,-r-.84,2*r+2,6,.8);
      for(let j=-r;j<=r;j+=3){
        box(seite,0x40516a,j,2.85,-r-.37,.27,5.87,.42);
        box(seite,0x97e6dc,j,3.13,-r-.12,.15,1.06,.066);
      }
      for(let j=0;j<3;j++)box(seite,j===1?0xbd5533:0x617387,0,4+j*.44,-r-.1,r*2,.3,.32);
    }
    seite.traverse(o=>{if(o.isMesh)o.userData.ufer=i});
  }
  if(og===2)return;
  for(const d of [-1,1]){
    const x=d*2.79,z=og?3:-3.56;
    rund(g,gold,x,3.58,z,.049,1.74,.049);
    rund(g,holz,x,2.78,z,.88,.1,.88);
    rund(g,gold,x,2.85,z,.92,.083,.92);
    for(let j=0;j<8;j++){
      const u=x+Math.cos(j*pi/4)*.36,v=z+Math.sin(j*pi/4)*.36;
      ball(g,licht,u,2.65,v,.141,.37,.14);
    }
    ball(g,0xfff6cf,x,2.53,z,.287,.46,.287);
  }
}
