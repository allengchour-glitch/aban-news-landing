// Handzeichnungen auf dem vorhandenen Boden. Die freie Mitte bleibt begehbar.
export function intarsien(g,n){
  const pi=Math.PI, hell="#ffefce", messing="#edb95f", tinte="#223150", eis="#abf8fa";
  const linie=(c,w,...p)=>{
    g.strokeStyle=c;g.lineWidth=w;g.beginPath();
    for(let i=0;i<p.length;i+=2)g.lineTo(p[i],p[i+1]);
    g.stroke();
  };
  function kreis(x,y,r,c,w){
    g.beginPath();g.arc(x,y,r,0,2*pi);
    if(w){g.lineWidth=w;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}
  }
  function matte(x,y,w,h,c,rand){
    g.fillStyle=c;g.fillRect(x,y,w,h);
    g.lineWidth=.045;g.strokeStyle=rand;g.strokeRect(x+.08,y+.08,w-.16,h-.16);
  }
  function fugen(x,y,w,h,c){
    for(let i=.29;i<h;i+=.29)linie(c,.023,x,y+i,x+w,y+i);
  }
  function streifen(x,y,w,c){
    for(let i=0;i<w-.18;i+=.31)linie(c,.13,x+i,y,x+i+.16,y-.19);
  }
  function stern(x,y,r,c,zacken=8){
    g.save();g.translate(x,y);
    for(let i=0;i<zacken;i++){
      g.rotate(2*pi/zacken);g.fillStyle=c;g.beginPath();g.moveTo(0,-r);
      g.lineTo(r*.14,0);g.lineTo(-r*.14,0);g.fill();
    }g.restore();
  }
  function text(s,x,y,c,k){
    g.save();g.translate(x,y);g.scale(k/100,k/100);g.textAlign="center";
    g.font="bold 100px sans-serif";g.fillStyle=c;g.fillText(s,0,0);g.restore();
  }
  g.save();
  g.lineCap="round";
  switch(n){
    case 0: // Mosaikfliesen und Teakdeck
      matte(-3.49,-4.6,1.96,3.16,"#279caa",hell);
      for(let i=0;i<7;i++)linie("#91e1d8",.022,-3.38+i*.29,-4.5,-3.38+i*.29,-1.55);
      fugen(-3.4,-4.5,1.77,2.95,"#91e1d8");
      matte(1.57,-4.53,3,3,"#bf7b44",hell);fugen(1.63,-4.47,2.89,2.87,"#653e36");
      for(const d of [-1,1]){
        matte(d*3-.84,1.58,1.68,3.8,"#ffe3a4",hell);
        for(let i=0;i<6;i++)linie(d===1?"#359597":"#df7354",.14,d*3-.72,1.86+i*.6,d*3+.72,1.86+i*.6);
      }
      for(let j=0;j<3;j++)for(let i=0;i<10;i++){
        const x=i*.18-.9;
        linie("#168da499",.065,x,.24*j+.09*Math.sin(i*1.25),x+.18,.24*j+.09*Math.sin((i+1)*1.25));
      }break;
    case 1: // Samt und Schneiderkreide
      matte(-3.49,-4.6,1.97,3.12,"#402751",messing);
      g.setLineDash([.1,.09]);linie(hell,.038,-3.2,-4.19,-2,-3.63,-2.31,-2.42,-1.83,-1.73);g.setLineDash([]);
      for(const d of [-1,1]){
        const y=d*3.3;
        kreis(d*2.96,y,1.33,"#973965");kreis(d*2.96,y,1.21,messing,.058);
        for(let j=0;j<16;j++)kreis(d*2.96+1.04*Math.cos(j*pi/8),y+1.04*Math.sin(j*pi/8),.045,hell);
      }
      stern(0,0,1.19,"#7c3679aa",8);
      for(let j=0;j<12;j++)kreis(1.41*Math.cos(j*pi/6),1.41*Math.sin(j*pi/6),.07,hell);break;
    case 2: // Gepäckabgabe und Wartezone
      matte(-3.48,-4.61,1.95,3.09,"#37506a",hell);streifen(-3.31,-1.67,1.7,messing);
      matte(1.54,-4.25,3,2.58,"#224f70",eis);
      for(const x of [2,3,4]){linie(hell,.05,x-.39,-1.94,x+.39,-1.94);kreis(x,-2.22,.069,messing)}
      for(const d of [-1,1])for(let i=0;i<4;i++)linie("#2a4c6f",.044,2*d,1.74+i*.75,3.4*d,1.74+i*.75);
      kreis(0,0,1.18,"#214667");text("07",0,.4,hell,1.19);break;
    case 3: // Karierte Marktdecken und kleine Kreideschilder
      for(const d of [-1,1]){
        const x=d===1?1.55:-3.47,w=d===1?2.91:1.92;
        matte(x,-3.62,w,2.08,d===1?"#ce5841":"#276746",hell);
        for(let j=.16;j<w;j+=.32)linie("#ffffff46",.138,x+j,-3.49,x+j,-1.69);
        for(let j=0;j<6;j++)linie("#ffffff46",.138,x+.11,-3.36+j*.33,x+w-.11,-3.36+j*.33);
      }
      for(let i=0;i<6;i++){g.rotate(pi/3);kreis(0,.58,.31,"#578849aa")}
      kreis(0,0,.28,messing);break;
    case 5: // Budenpodeste und Sternenparkett
      for(const d of [-1,1]){
        const x=d<0?-3.47:1.52,w=d<0?1.91:3;
        matte(x,-4.59,w,3.08,d<0?"#194d74":"#bd375f",hell);
        for(let i=.22;i<w;i+=.37)kreis(x+i,-1.76,.065,"#fff299");
        for(let j=0;j<4;j++)stern(x+.22,-2.1-j*.66,.14,hell,5);
      }
      kreis(0,0,1.17,"#b72754");kreis(0,0,1.05,hell,.056);stern(0,0,.98,messing,5);break;
    case 6: // Schmiedesteine und Jahresringe
      for(let i=0;i<24;i++){
        const x=-2.67+1.1*Math.cos(i*pi/12),z=-3+1.41*Math.sin(i*pi/12);
        kreis(x,z,.181,i%2?"#795843":"#ae8560");
      }
      matte(1.57,-3.78,3.02,1.67,"#92502a","#613024");fugen(1.69,-3.75,2.77,1.56,"#532d22");
      for(let i=0;i<4;i++)kreis(-3,3,1.45-i*.183,"#ebce9e",.106);
      for(let i=0;i<4;i++)kreis(.05*i,0,.98-i*.21,"#99562aad",.046);break;
    case 7: // Eisrisse, Messskala und Pinguinspuren
      matte(-3.43,-4.58,1.92,3.14,"#3b6493",hell);
      for(let i=0;i<12;i++)linie(hell,.038,-1.69,-1.79-i*.2,i%3?-1.85:-2.04,-1.79-i*.2);
      for(let i=0;i<8;i++){
        const a=i*pi/4;
        linie("#f2ffff",.045,2,-3,2+.76*Math.cos(a),-3+.59*Math.sin(a),
          2+1.09*Math.cos(a+.17),-3+1.13*Math.sin(a+.17));
        kreis(2.72+.15*(-1)**i,1.84+i*.41,.082,"#4587b793");
      }
      for(let i=0;i<6;i++){g.rotate(pi/3);linie(hell,.072,0,0,0,1.08);linie(hell,.054,-.29,.88,0,.56,.29,.88)}break;
    case 8: // Zwei Druckplatten mit Leuchtbahnen
      for(const d of [-1,1]){
        const x=d<0?-3.48:1.52,w=d<0?1.97:3;
        matte(x,-4.56,w,3.06,"#27263f",d>0?eis:"#ff9b60");
        for(let j=0;j<3;j++){
          const y=j*.17;
          linie(d>0?eis:messing,.044,x+.19,-3.91+y,x+.51,-3.91+y,x+.94,-4.34+y,x+w-.16,-4.34+y);
          kreis(x+.19,-3.91+y,.059,hell);
        }
      }
      kreis(0,0,1.25,tinte);kreis(0,0,.95,eis,.055);kreis(0,0,.59,"#68a6ff",.044);kreis(.94,0,.12,messing);break;
    case 9: // Tauwerk und gepunktete Schatzroute
      for(const d of [-1,1]){
        const x=d===1?3:-2.53;
        for(let i=0;i<3;i++)kreis(x,-3,.97+i*.088,i===1?"#754333":"#e8ad61",.066);
      }
      g.setLineDash([.17,.13]);linie(tinte,.062,-3.2,2.63,-2,2.03,-1.73,.67,.36,-.785,1.83,-2,2.93,-2.12);g.setLineDash([]);
      for(const d of [-1,1])linie("#b72921",.12,2.61,-2.14+d*.28,3.25,-2.14-d*.28);
      stern(0,0,1.1,"#77372e",8);stern(0,0,.87,messing,4);break;
    case 10: // Zuckerguss mit Streuseln
      for(const d of [-1,1]){
        const x=d===1?3:-2.57;
        kreis(x,-3,1.39,d===1?"#42bfb8":"#dc6297");
        for(let i=0;i<24;i++)kreis(x+1.25*Math.cos(i*pi/12),-3+1.25*Math.sin(i*pi/12),.155,hell);
      }
      kreis(0,0,1.18,hell);
      for(let i=0;i<8;i++){g.rotate(pi/4);g.fillStyle="#e45678";g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(.14,.62,-.45,1.085);g.lineTo(0,1.18);g.quadraticCurveTo(.42,.5,0,0);g.fill()}break;
    case 11: // Konstellationen und Runenkreise
      for(const d of [-1,1]){
        const x=d>0?3:-2.56;
        kreis(x,-3,1.29,"#251d49");kreis(x,-3,1.21,eis,.037);
        for(let j=0;j<8;j++){const a=j*pi/4;stern(x+Math.cos(a),-3+Math.sin(a),.135,messing,4)}
      }
      kreis(0,0,1.2,"#342156");stern(0,0,1.12,eis,8);kreis(0,0,.69,messing,.055);break;
    case 12: // Markierungen für die Seilwinde und das Kühlhaus
      for(const d of [-1,1]){
        const x=d===1?1.55:-3.46,w=d===1?2.96:1.92;
        matte(x,-4.55,w,2.99,"#172732ab",d>0?eis:messing);
        streifen(x+.16,-1.74,w-.23,d>0?eis:messing);
      }
      for(let i=0;i<3;i++)linie("#d2faff",.067,-4.48,2.22+i*.87,-2.2,2.22+i*.87);break;
  }
  g.restore();
}
