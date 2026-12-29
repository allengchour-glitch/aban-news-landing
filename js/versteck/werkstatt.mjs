// Vorderseite zeigt nach +z. Alle Maße bleiben innerhalb eines Stellplatzes.
const namen=[
  ["Handtuchregal","Saftbar"],["Garnregal","Schminktisch"],["Gepäckband","Abflugtafel"],
  ["Gemüseauslage","Brezelständer"],null,["Dosenwerfen","Zuckerwattewagen"],
  ["Werkzeugwand","Schleifstein"],["Wetterstation","Eisangel"],["Probenlabor","Ladedock"],
  ["Sextant","Goldtruhe"],["Backofen","Eistheke"],["Schriftrollen","Drachennest"],
  ["Ankerwinde","Hafenfunk"]
];
export function einzelstueck(n,typ,{box,rund,ball,kegel,ring}){
  const g=new THREE.Group(),pi=Math.PI,paar=[-1,1];
  const b=(...a)=>box(g,...a),u=(c,x,y,z,w,h,a=0)=>rund(g,c,x,y,z,w,h,w,0,a);
  const o=(c,x,y,z,w,h=w,d=w)=>ball(g,c,x,y,z,w,h,d);
  const r=(c,x,y,z,w,h=w,a=0)=>ring(g,c,x,y,z,w,h,.083,0,a);
  const kupfer=0xbd653b,holz=0x733b28,hell=0xffefd2,dunkel=0x202239,stahl=0x687b99,
    gold=0xffbc46,rot=0xdf424a,blau=0x2479ac,mint=0x39cbb6,rosa=0xff87b0,gruen=0x479556;
  const tresen=(c,f=hell)=>{
    b(c,0,.4,0,.86,.79,.66);b(f,0,.8,0,.93,.095,.74);
    b(dunkel,0,.085,0,.88,.1,.68);b(f,0,.66,.337,.85,.048,.031);
  };
  const rahmen=(c,h=1.51)=>{
    for(const d of paar)b(c,d*.393,h/2,-.266,.07,h,.08);
    b(c,0,h,-.266,.86,.075,.08);
  };
  const tafel=(c,h)=>{rahmen(stahl,h);b(c,0,h-.34,-.23,.88,.72,.12)};
  const sockel=(c,h)=>{u(dunkel,0,.067,0,.71,.13);u(c,0,h/2,0,.095,h)};
  const rollen=()=>{for(const d of paar)u(dunkel,.29*d,.15,.32,.26,.09,pi/2)};
  const stapel=(c,h)=>{for(let i=0;i<3;i++)b(i%2?hell:c,0,h+i*.088,0,.61,.086,.46)};
  const spalten=[-.27,0,.27];
  switch(2*n+(typ===-33?1:0)){
    case 0: // Gefaltete Badetücher, drei gerollte Strandmatten
      rahmen(holz,1.53);
      for(const d of paar)b(kupfer,d*.4,.76,.23,.055,1.5,.065);
      for(let i=0;i<3;i++)b(holz,0,.16+.46*i,0,.86,.066,.58);
      stapel(mint,.245);stapel(rosa,.705);
      spalten.forEach((x,i)=>u([mint,hell,gold][i],x,1.245,0,.24,.51,pi/2));break;
    case 1:
      tresen(0x168786);rahmen(holz,1.55);
      for(let i=-2;i<=2;i++)b(i%2?hell:rot,i*.18,1.56,0,.179,.1,.76,0,.17);
      for(const d of paar){
        u(d>0?gold:rosa,d*.2,1.02,0,.26,.34);u(hell,d*.2,1.21,0,.28,.044);
        u(mint,d*.2,1.316,0,.036,.19);o(gruen,d*.28,1.24,0,.12,.07,.07);
      }break;
    case 2:
      tafel(holz,1.61);tresen(0x724670,gold);
      for(const y of [1.02,1.33])b(kupfer,0,y,0,.84,.04,.36);
      for(let i=0;i<2;i++)spalten.forEach((x,j)=>{
        u([mint,rot,gold,rosa,blau,hell][3*i+j],x,1.151+i*.31,0,.165,.2);
        u(hell,x,1.262+i*.31,0,.21,.038);
      });break;
    case 3:
      tresen(0x99547d,gold);b(gold,0,1.19,-.22,.74,.73,.08);
      b(0xb9e5ee,0,1.19,-.167,.63,.615,.04);
      for(const d of paar)for(let i=0;i<4;i++)o(hell,d*.363,.96+i*.155,-.15,.078);
      for(const d of paar){u(d>0?rosa:rot,d*.23,.95,.15,.135,.2);u(dunkel,d*.23,1.08,.15,.095,.07)}break;
    case 4:
      b(stahl,0,.31,0,.985,.62,.75);b(dunkel,0,.628,0,.99,.04,.67);
      for(let i=-2;i<=2;i++)b(0x414856,.19*i,.657,0,.164,.023,.61);
      b(0xcd522b,0,.844,0,.58,.35,.44);b(holz,0,1.041,0,.25,.066,.09);
      for(const d of paar)b(gold,d*.18,.846,0,.045,.37,.45);break;
    case 5:
      tafel(dunkel,1.67);
      for(let i=0;i<4;i++){
        const y=1.54-.14*i;
        b(i===1?rot:mint,-.302,y,-.15,.142,.06,.03);
        b(hell,-.04,y,-.15,.273,.04,.03);b(gold,.264,y,-.15,.155,.046,.03);
      }
      b(blau,0,.49,-.23,.87,.25,.11);b(hell,0,.49,-.15,.48,.04,.05);
      for(const d of paar)b(hell,.176,.49+d*.053,-.15,.15,.037,.05,d*.72);break;
    case 6:
      tresen(holz,kupfer);
      for(const d of paar)b(holz,0,.938,d*.321,.86,.197,.067);
      spalten.forEach((x,i)=>spalten.forEach(z=>{
        o([rot,gruen,gold][i],x,.973,z*.73,.245);
        o(0x368b42,x+.046,1.092,z*.73,.1,.055,.06);
      }));break;
    case 7:
      tresen(0x763e2a);rahmen(holz,1.63);
      for(const d of paar){
        b(gold,.21*d,1.49,-.125,.047,.05,.32);
        for(const i of paar)r(0xd77b2d,.21*d+i*.075,1.306,0,.238,.27);
        b(0xf9ad51,.21*d,1.24,.035,.34,.062,.085,d*.47);
      }break;
    case 10:
      tresen(blau,gold);
      for(let i=0;i<3;i++)for(let j=0;j<3-i;j++){
        const x=.245*(j-1+i/2),y=.972+.247*i;
        u(i===1?blau:rot,x,y,0,.212,.24);u(hell,x,y,0,.224,.064);
      }break;
    case 11:
      tresen(rosa,mint);rollen();u(hell,0,.93,0,.695,.18);
      for(const d of paar){
        b(hell,d*.179,1.183,0,.038,.46,.038,-d*.31);
        o(d>0?0x92edff:0xffbadc,d*.253,1.44,0,.39,.48,.388);
      }break;
    case 12:
      tafel(holz,1.6);tresen(0x674136,stahl);
      spalten.forEach((x,i)=>{
        b(kupfer,x,1.16,0,.054,.495,.056,.12);
        b(i===1?dunkel:stahl,x-.024,1.39,0,.221,.141,.16,.12);
      });break;
    case 13:
      for(const d of paar)b(holz,0,.45,.184*d,.18,.89,.078);
      b(kupfer,0,.115,0,.78,.22,.63);u(stahl,0,.857,0,.77,.268,pi/2);
      u(holz,0,.857,.194,.166,.164,pi/2);b(gold,.127,.857,.291,.346,.061,.063);
      u(kupfer,.27,.857,.356,.081,.174,pi/2);break;
    case 14:
      sockel(stahl,1.53);b(blau,0,.81,0,.55,.47,.38);b(mint,0,.82,.204,.394,.251,.036);
      for(let i=0;i<3;i++){
        const a=i*pi*2/3;
        b(stahl,.155*Math.cos(a),1.49,.155*Math.sin(a),.34,.044,.037).rotation.y=-a;
        o(rot,.33*Math.cos(a),1.49,.33*Math.sin(a),.195,.145,.195);
      }break;
    case 15:
      u(0x3ba4da,0,.054,0,.88,.1);u(0x183359,0,.118,0,.603,.044);
      b(kupfer,-.124,.687,0,.052,1.33,.048,-.33);
      b(hell,.102,.85,0,.019,.85,.02);o(rot,.102,.408,0,.125,.2,.125);
      for(const d of paar)o(hell,.22*d,.142,-.255,.24,.17,.27);break;
    case 16:
      tresen(0x585078,stahl);
      spalten.forEach((x,i)=>{
        u([mint,rosa,gold][i],x,1.125,0,.168,.51);
        for(const h of [.906,1.378])u(dunkel,x,h,0,.22,.087);
        o(hell,x-.032,1.22,.068,.049);
      });break;
    case 17:
      tafel(0x373456,1.42);u(stahl,0,.111,0,.85,.22);u(mint,0,.235,0,.684,.047);
      for(const d of paar)b(mint,d*.33,1.07,-.153,.058,.586,.04);
      for(let i=0;i<3;i++)b(i===2?gold:mint,0,.864+i*.183,-.158,.36,.112,.056);break;
    case 18:
      sockel(holz,.85);u(holz,0,.828,0,.778,.1);r(gold,0,1.215,0,.636);
      b(kupfer,0,1.226,.044,.061,.742,.082,-.52);
      u(dunkel,0,1.24,.145,.159,.35,pi/2);u(mint,0,1.24,.327,.135,.04,pi/2);break;
    case 19:
      b(holz,0,.317,0,.833,.619,.66);b(kupfer,0,.916,-.293,.854,.65,.116,0,-.17);
      for(const d of paar)b(gold,d*.294,.318,0,.076,.635,.681);
      for(let i=0;i<8;i++)u(i%2?gold:0xffdf56,(i%4-1.5)*.183,.64+i*.011,i<4?.154:-.056,.199,.104);
      o(mint,0,.79,0,.17);break;
    case 20:
      tresen(0xb65860,hell);b(dunkel,0,.394,.339,.63,.429,.055);
      b(0xff9937,0,.39,.38,.516,.271,.038);
      for(const d of paar)o(0xffe083,d*.123,.367,.405,.197,.092,.046);
      u(rosa,0,1,0,.439,.287);u(hell,0,1.16,0,.48,.063);o(rot,0,1.245,0,.131);break;
    case 21:
      tresen(mint,hell);
      spalten.forEach((x,i)=>{
        for(const d of paar)o((d<0?[mint,rosa,gold]:[rosa,hell,0x92533b])[i],x,.889,d*.145,.26);
      });
      for(const d of paar)b(gold,d*.4,1.127,-.23,.046,.626,.045);
      b(rosa,0,1.45,0,.929,.11,.655);break;
    case 22:
      rahmen(holz,1.49);b(holz,0,.765,-.22,.82,1.47,.113);
      for(const y of [.177,.649,1.12]){
        b(kupfer,0,y,0,.884,.069,.57);
        spalten.forEach((x,i)=>{
          u(hell,x,y+.15,0,.202,.47,pi/2);u(i===1?rot:gold,x,y+.15,.24,.108,.067,pi/2);
        });
      }break;
    case 23:
      for(let i=0;i<3;i++)u(i%2?kupfer:holz,0,.117+i*.126,0,.692+i*.102,.155);
      for(const d of paar)o(d>0?mint:rosa,d*.176,.673,0,.36,.569,.391);
      for(const d of paar)o(gold,.176*d,.731,.172,.094,.158,.056);break;
    case 24:
      b(blau,0,.127,0,.864,.254,.739);
      for(const d of paar)b(stahl,d*.342,.494,0,.106,.771,.576);
      for(let i=-3;i<=3;i++)r(0xf0bc78,.079*i,.635,0,.555,.555).rotation.y=pi/2;
      b(gold,0,.635,0,.84,.085,.085);break;
    case 25:
      tresen(0x285379,stahl);b(dunkel,0,1.085,0,.69,.475,.427);
      b(mint,-.122,1.089,.224,.34,.198,.036);
      for(const d of paar)u(d>0?rot:gold,.188,1.089+d*.1,.241,.093,.087,pi/2);
      u(stahl,.274,1.493,-.12,.038,.459);o(rot,.274,1.734,-.12,.088);break;
  }
  return {modell:g,name:namen[n][-32-typ]};
}
