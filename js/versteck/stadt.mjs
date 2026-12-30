import {ferien} from "./strand.mjs?v=d18b5f5ddb66";
// Gebäude und Kollisionen nutzen denselben Standort und denselben Grundriss.
export const orte=[
  [-4,-5,"Golf",0x47bb87,["minigolf","park","wildnis"]],
  [4,-5,"Airport",0x5db8ff,["flug","orbital","sprung"]],
  [-4,0,"Arcade",0xff5484,["kritzelblitz","wort","bruecke"]],
  [4,0,"Arena",0xff884a,["rift","survivor","tempel","dungeon","zusammen"]],
  [-4,5,"Viertel",0xf2b957,["lebenspfad","traumhaus","menschheit"]],
  [4,5,"Racing",0xa38aff,["racer","rallye","auto-rennen"]]
];
export function stadtplan(a){
  const teile=[];
  for(let x=-a;x<=a;x++)for(let z=-a;z<=a;z++){
    if(Math.max(Math.abs(x),Math.abs(z))===a)teile.push({x,z,typ:-1});
    else if(orte.some(([i,j])=>Math.abs(x-i)<=1&&Math.abs(z-j)<=1)||Math.abs(x)===8&&z%3===0)
      teile.push({x,z,typ:-19});
  }
  for(const x of [-2,2])for(const z of [-8,-2,2,8])
    teile.push({x,z,typ:-19});
  return teile;
}
export function bauen(g,{box,rund,ball,kegel,ring},schild){
  const creme=0xffecd0,blau=0x17334d,licht=0x9dffff;
  for(const [x,z,name,c] of orte){
    const v=Math.sign(x);
    box(g,blau,x,.19,z,2.99,.38,2.99);
    box(g,c,x,.89,z,2.83,1.2,2.82);
    box(g,creme,x,1.53,z,3,.18,3);
    for(let j=-1;j<=1;j++){
      box(g,blau,x+j*.87,.86,z+1.42,.75,1.17,.08);
      box(g,licht,x+j*.87,1.03,z+1.47,.61,.62,.03);
      box(g,blau,x-v*1.43,.88,z+j*.86,.08,1.17,.68);
      box(g,licht,x-v*1.48,1.04,z+j*.86,.03,.63,.52);
    }
    if(name==="Golf"||name==="Viertel"){
      for(let j=-3;j<=3;j++)box(g,j%2?creme:c,x+.4*j,1.44,z+1.55,.405,.13,.56,0,.21);
    }else if(name==="Racing"){
      for(let i=0;i<2;i++)for(let j=-5;j<=5;j++)
        box(g,(i+j)%2?blau:creme,x+j*.25,1.31+i*.14,z+1.55,.25,.14,.21);
    }else{
      box(g,blau,x,1.45,z+1.55,2.94,.22,.44);
      box(g,name==="Arcade"?0xff488f:licht,x,1.46,z+1.79,2.91,.052,.05);
      for(let i=-4;i<=4;i++)ball(g,creme,x+i*.31,1.37,z+1.79,.072,.072,.074);
    }
    // Die vorderen Schilder ragen über den Gehweg, damit sie im Hochformat lesbar bleiben.
    const sx=x-v*(z>0 ? .89 : .23),sz=z+1.51;
    const sy=z>0?2.65:1.92;
    box(g,blau,sx,sy,sz-.07,2.57,1.04,.1);
    schild(g,name,"#"+c.toString(16),sx,sy,sz,2.55,1.02);
    for(let i=0;i<4;i++)box(g,creme,x-v*(1.68+.28*i),.028,z,.14,.025,1.24);
    if(name==="Golf"){
      rund(g,0x68cf67,x,1.68,z,2.6,.16,2.6);
      rund(g,creme,x+.35,2.52,z,.052,1.65,.052);
      box(g,0xff4655,x+.75,3.13,z,.8,.46,.055);
      ball(g,creme,x-.5,2.15,z,.87,.87,.87);
    }else if(name==="Airport"){
      box(g,blau,x,1.69,z,2.5,.14,2.65);
      ball(g,creme,x,2.12,z,.56,.42,2.71);
      box(g,c,x,2.14,z,2.84,.14,.59);
      box(g,c,x,2.39,z-1,.14,.72,.53);
      ball(g,blau,x,2.26,z+.62,.46,.28,.55);
      for(const i of [-1,1])rund(g,blau,x+i*.83,2,z+.13,.32,.73,.32,0,Math.PI/2);
    }else if(name==="Arcade"){
      box(g,blau,x,2.24,z,2.5,1.27,.65);
      for(const i of [-1,1])ball(g,c,x+i*.93,1.94,z,.85,1.06,.74);
      for(const i of [-1,1])box(g,creme,x-.64,2.31,z+.35,i===1?.6:.17,i===1?.17:.6,.1);
      for(const i of [-1,1])ball(g,i===1?licht:0xffda54,x+.62+i*.2,2.29+i*.13,z+.35,.26,.26,.19);
    }else if(name==="Arena"){
      rund(g,0x35bb81,x,2.09,z,1.97,.12,1.97);
      ball(g,0xffbe2a,x,2.75,z,.82,.86,.82);
      for(const i of [-1,1])ring(g,0xffcc56,x+i*.38,2.78,z,.52,.61,.46);
      rund(g,0xffce5c,x,2.36,z,.19,.47,.19);
      for(let i=0;i<3;i++)ring(g,i===1?c:creme,x,1.74+i*.25,z,2.5+i*.2,2.5+i*.2,.51,0,Math.PI/2);
      for(const i of [-1,1]){
        rund(g,blau,x+i,2.32,z-1,.08,1.65,.08);
        box(g,licht,x+i,3.13,z-1,.85,.43,.22);
      }
    }else if(name==="Viertel"){
      box(g,creme,x,2.03,z,2.6,1,2.55);
      for(const i of [-1,1]){
        box(g,blau,x+i*.67,2.12,z+1.29,.6,.64,.05);
      }
    }else{
      for(let i=0;i<6;i++)for(let j=0;j<2;j++)box(g,(i+j)%2?blau:creme,x+(i-2.5)*.48,1.67,z+j*.48-.22,.48,.09,.48);
      // Ein kleiner Rennwagen auf dem Karodach.
      box(g,0xff473e,x,2.12,z,2.24,.4,.99);
      box(g,blau,x+.12,2.48,z,1.14,.41,.89);
      box(g,0x97ebff,x+.1,2.49,z+.46,.93,.29,.04);
      box(g,0xff473e,x+.12,2.69,z,1.29,.12,.98);
      box(g,creme,x+1.05,2.48,z,.33,.09,1.14);
      for(const i of [-1,1])for(const j of [-1,1]){
        rund(g,blau,x+i*.71,2.02,z+j*.51,.62,.25,.62,0,Math.PI/2);
        rund(g,creme,x+i*.71,2.02,z+j*.65,.32,.035,.32,0,Math.PI/2);
      }
    }
  }
  for(const x of [-8,8])for(let z=-9;z<=9;z+=3){
    if(x<0&&z>=-3)continue;
    rund(g,0x994932,x,.56,z,.31,1.1,.31);
    for(let i=0;i<3;i++)kegel(g,[0x247457,0x329769,0x8dcf6b][i],x,1.22+i*.55,z,1.5-i*.22,1.45,1.5-i*.22);
  }
  // Lichterketten auf der Rückseite des Platzes, über Augenhöhe.
  for(const z of [-8.7,-4]){
    for(let j=-6;j<=6;j++){
      const y=2.56+.021*j*j;
      box(g,blau,j*.53,y,z,.56,.035,.036,.078*j);
      ball(g,[0xffe294,0xff805e,licht][(j+6)%3],j*.53,y-.11,z,.14,.17,.14);
    }
    for(const x of [-3.47,3.47])rund(g,blau,x,1.72,z,.068,3.44,.068);
  }
  for(const x of [-1.6,1.6]){
    for(let i=-9;i<=9;i++)box(g,0xffe0a9,x,.018,i,.055,.022,.86);
    for(const z of [-8,-2,2,8]){
      const d=1.25*x;
      box(g,0x8c553f,d,.24,z,.61,.47,1.02);
      box(g,0xffdeaa,d,.46,z,.67,.13,1.08);
      for(let j=-1;j<=1;j++){
        ball(g,0x468d61,d,.59,z+j*.38,.61,.39,.53);
        for(const i of [-1,1])ball(g,j?0xff9869:0xffea9b,d+i*.13,.78,z+j*.38,.17,.16,.17);
      }
      rund(g,blau,d,1.34,z,.082,1.93,.082);
      ball(g,0xffefaf,d,2.29,z,.44,.54,.44);
      kegel(g,blau,d,2.61,z,.56,.28,.56);
    }
  }
  for(const i of [-1,1])for(const z of [-5,0,5]){
    box(g,0xfff0c6,i*.31,.025,z-1.66,.76,.02,.115,0,0).rotation.y=i*.56;
  }
  ferien(g,{box,rund,ball,kegel,ring},schild);
  schild(g,"ARCADE CITY","#ffe874",0,2.92,-10.3,5.6,1.52);
  for(const x of [-2.42,2.42])rund(g,blau,x,1.52,-10.48,.16,3.06,.16);
  for(let i=-5;i<=5;i++){
    const h=1.8+((i+6)*7%5)*.61;
    box(g,0x426a83,i*2.55,h/2,-12.9,2.42,h,2.6);
    for(let j=1;j<h;j++)box(g,j%3?0xffd58c:licht,i*2.55,j,-11.58,1.9,.25,.06);
  }
}
