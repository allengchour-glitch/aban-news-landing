// Das gleiche Möbelraster steuert Modell und Laufwege. Die Mittelachsen bleiben frei.
const möbel=[
  [-4,-3,"sofa"],[4,3,"sofa"],[-4,-1,"tisch"],[4,5,"tisch"],
  [-6,-3,"lampe"],[6,3,"lampe"],[-2,-3,"baum"],[2,3,"baum"],
  [-4,-7,"regal"],[4,-7,"regal"],[0,-9,"aquarium"],[4,-3,"aquarium"],
  [-7,4,"regal"],[-4,6,"sofa"],[-6,6,"baum"],[-2,6,"lampe"],
  [8,-5,"baum"],[-8,-5,"baum"],[8,7,"baum"],[-8,7,"baum"],
  [8,-2,"lampe"],[-8,-2,"lampe"],[7,8,"tisch"],[-4,8,"tisch"]
];
function plan(stil){
  return möbel.map(([x,z,art])=>[stil===1?-x:x,z,art]);
}
export function grundplan(a,stil){
  const teile=[];
  for(let i=-a;i<=a;i++)for(const k of [-a,a]){
    teile.push({x:i,z:k,typ:-1});
    if(Math.abs(i)<a)teile.push({x:k,z:i,typ:-1});
  }
  for(const [x,z,art] of plan(stil)){
    const r=art==="baum"||art==="lampe"?0:1;
    for(let i=-r;i<=r;i++)teile.push({x:x+i,z,typ:-19});
  }
  return teile;
}
export function einrichten(g,{box,rund,ball,kegel},haus){
  const [polster,holz,kissen]=[[0x168b87,0x9f572d,0xffc163],[0xce507a,0x703b4c,0xffe0c3],[0x3177c6,0x463665,0xbdebd9]][haus.stil]||[0x168b87,0x9f572d,0xffc163];
  const gold=0xf4ab49,creme=0xfff6d8;
  for(const [x,z,art] of plan(haus.plan)){
    const b=(c,u,y,v,w,h,d)=>box(g,c,x+u,y,z+v,w,h,d);
    const r=(c,u,y,v,w,h)=>rund(g,c,x+u,y,z+v,w,h,w);
    if(art==="sofa"){
      b(holz,0,.15,0,2.85,.23,.86);
      b(polster,0,.57,-.32,2.93,.83,.24);
      for(const i of [-1,0,1])b(polster,i*.83,.36,.09,.8,.25,.71);
      for(const k of [-1,1]){
        b(polster,k*1.34,.47,0,.26,.6,.94);
        b(kissen,k*.89,.65,.02,.43,.43,.23).rotation.z=k*.21;
      }
      b(polster,0,.012,1.35,3.75,.02,1.66);
      for(const k of [-1,1])b(kissen,0,.025,1.35+.68*k,3.55,.007,.038);
    }else if(art==="tisch"){
      for(const i of [-1,1])b(holz,i,.24,0,.2,.48,.69);
      b(holz,0,.51,0,2.7,.12,.81);
      for(const i of [-1,1]){
        r(creme,i*.82,.59,0,.39,.037);
        r(i===1?polster:gold,i*.82,.69,0,.23,.18);
        r(0x542d21,i*.82,.78,0,.17,.012);
      }
      if(haus.deko===1){
        b(0x29304b,0,.64,0,.83,.12,.52);
        r(0x141423,-.1,.71,0,.43,.035);r(gold,-.1,.735,0,.14,.02);
        b(creme,.19,.76,0,.042,.035,.33).rotation.y=.32;
      }else if(haus.deko===2){
        for(let i=0;i<3;i++)b([polster,gold,creme][i],0,.61+i*.076,0,.48,.07,.32).rotation.y=i*.17;
      }else{
        r(polster,0,.7,0,.27,.26);
        for(const k of [-1,0,1])ball(g,k?gold:creme,x+k*.12,.86+(k?0:.1),z,.2,.19,.2);
      }
    }else if(art==="aquarium"){
      b(holz,0,.29,0,2.75,.56,.8);b(0x117aa4,0,.99,0,2.68,.89,.72);
      for(const k of [-1,1])b(gold,0,.99+k*.46,0,2.8,.075,.84);
      for(let i=0;i<5;i++){
        const u=i*.49-.99,y=.94+.18*Math.sin(i*4);
        b(i%2?creme:gold,u,y,.38,.24,.14,.08);
        b(0xff7846,u-.16,y,.38,.09,.15,.045);
        b(0x122642,u+.07,y+.02,.427,.036,.036,.022);
        r(0x75e6e4,u+.15,y+.14,.38,.04,.055);
      }
    }else if(art==="regal"){
      b(holz,0,.78,-.28,2.8,1.55,.14);
      for(let j=0;j<4;j++){
        b(holz,0,.07+j*.49,0,2.9,.08,.67);
        if(j<3)for(let i=0;i<13;i++){
          const h=.25+(i*3+j)%5*.035;
          b([polster,gold,creme,0xc45a57][(i+j)%4],i*.20-1.2,.11+j*.49+h/2,0,.17,h,.43);
        }
      }
    }else if(art==="lampe"){
      r(holz,0,.07,0,.6,.13);r(gold,0,.76,0,.08,1.45);
      kegel(g,creme,x,1.53,z,.77,.61,.77);r(gold,0,1.28,0,.74,.045);
    }else{
      r(holz,0,.26,0,.66,.5);r(gold,0,.47,0,.72,.09);
      for(let k=0;k<6;k++){
        const a=k*Math.PI/3;
        ball(g,k%2?0x2f9876:0x89c75c,x+.2*Math.sin(a),.84+k*.055,z+.2*Math.cos(a),.36,.88,.32).rotation.z=.52*Math.sin(a);
      }
    }
  }
}

// Die Dielen und Lichtflecken werden beim Einzug einmal auf die Bodentextur gemalt.
export function parkett(textur,haus,a){
  const leinwand=textur.image,g=leinwand.getContext("2d"),k=leinwand.width/(2*a+1);
  g.setTransform(k,0,0,k,leinwand.width/2,leinwand.height/2);
  g.fillStyle="#573339";g.fillRect(-a-1,-a-1,2*a+2,2*a+2);
  const stil=haus.stil||0;
  for(let z=-24;z<24;z++)for(let x=-6;x<5;x++){
    const u=x*2.6+(z%2)*1.3,v=z*.5;
    const w=Math.sin(79*x+43*z);
    g.fillStyle="hsl("+[30,17,33][stil]+" "+[57,44,29][stil]+"% "+(62+5*w)+"%)";
    g.fillRect(u,v,2.585,.485);
    g.fillStyle="#ffedbc77";g.fillRect(u,v,2.58,.027);
    g.strokeStyle="#6436362d";g.lineWidth=.014;
    for(const d of [.12,.25,.38]){
      g.beginPath();g.moveTo(u,v+d);
      g.bezierCurveTo(u+.73,v+d+w*.11,u+1.38,v+d-w*.1,u+2.58,v+d);g.stroke();
    }
  }
  for(const [x,z,art] of plan(haus.plan)){
    const r=art==="lampe"?2.5:1.18;
    const licht=g.createRadialGradient(x,z,0,x,z,r);
    licht.addColorStop(0,art==="lampe"?"#fff4a7cf":art==="aquarium"?"#50cbff95":"#3c102364");
    licht.addColorStop(1,"#301b2400");g.fillStyle=licht;g.fillRect(x-r,z-r,2*r,2*r);
  }
  textur.needsUpdate=true;
}
