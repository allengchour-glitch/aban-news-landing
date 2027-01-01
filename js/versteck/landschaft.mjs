import {muster} from "./atmosphaere.mjs?v=23";
import {tageslicht} from "./umfeld.mjs?v=23";
import {intarsien} from "./intarsien.mjs?v=19";
import {lauf} from "./etagen.mjs?v=14";
import { wege } from "./kulisse.mjs?v=23";
import { beton } from "./werft.mjs?v=8";
// Eine Textur pro Insel. Alle Muster entstehen einmal beim Kartenwechsel.
export function pflaster(n, radius, spiel,og=0) {
  const breite = 2 * radius + 1;
  const leinwand = document.createElement("canvas");
  leinwand.width = leinwand.height = breite > 24 ? 1536 : 1024;
  const g = leinwand.getContext("2d", { alpha: false });
  const k = leinwand.width / breite / 48;
  let seed = n + 1;
  const zufall = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  function punkt(x, y, r, farbe) {
    g.fillStyle = farbe;
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.fill();
  }
  function linie(farbe, dicke, ...punkte) {
    g.strokeStyle = farbe;
    g.lineWidth = dicke;
    g.beginPath();
    for (let i = 0; i < punkte.length; i += 2) g.lineTo(punkte[i], punkte[i+1]);
    g.stroke();
  }
  function feld(x, z, farbe) {
    if (n===12 || spiel && (n===6||n===11)) return;
    g.setTransform(k, 0, 0, k, (x + radius) * 48 * k, (z + radius) * 48 * k);
    if(n===4 && spiel){
      const gang=Math.abs(x)<=1||Math.abs(z)<=1;
      const holz=og===1&&z< -5;
      const fliese=!og&&x< -4||og===1&&Math.abs(x)<4&&z>1;
      const farbe=holz?"#986246":gang?["#a51e45","#166069","#435966"][og]:
        og===2?"#485361":fliese?((x+z)%2?"#e6d7b2":"#346b71"):og?"#b77660":"#be8058";
      g.fillStyle=farbe;g.fillRect(-1,-1,50,50);
      if(holz||!gang&&!fliese&&og!==2){
        for(let i=0;i<4;i++){
          const y=i*12;
          linie("#48263788",1,0,y,48,y);linie("#ffe49c77",1,0,y+1,48,y+1);
          const q=8+zufall()*32;
          linie("#53253277",1,q,y,q,y+12);
          linie("#39182544",.7,2,y+5,18,y+6,28,y+5,40,y+7);
        }
      }else if(gang&&og!==2){
        linie("#ffda8e50",1,0,24,24,0,48,24,24,48,0,24);
        punkt(24,24,2,"#ffdc85");
        for(const d of [-1,1])if(x===d&&Math.abs(z)>1||z===d&&Math.abs(x)>1){
          const a=d<0?4:44;
          for(const b of [a,a-d*3])if(x===d)linie("#f9cd72",1,b,0,b,48);
          else linie("#f9cd72",1,0,b,48,b);
        }
      }else{
        linie("#17293988",1.4,0,48,0,0,48,0);
        if(og===2)for(const u of [5,43])for(const v of [5,43])punkt(u,v,1.2,"#1d3346");
      }
      return;
    }
    const wiese = (n === 0 || n === 6 || n === 11) && x % 3 && z % 3;
    const steg = n === 9 || (n === 5 && (Math.abs(x) >= 3 || Math.abs(z) >= 3));
    const teppich = n === 4 && (!x || !z);
    g.fillStyle = wiese && !n ? "#83d59e" : "#" + farbe.toString(16).padStart(6, "0");
    g.fillRect(-1,-1,50,50);
    const licht = g.createLinearGradient(0,0,38,48);
    licht.addColorStop(0,"#fff9de24");
    licht.addColorStop(1,"#48124319");
    g.fillStyle = licht;
    g.fillRect(0,0,48,48);
    if (wiese) {
      for (let i = 0; i < 5; i++) {
        const u = 6 + zufall()*36, v = 6 + zufall()*36;
        linie(i%2 ? "#19444340" : "#f2ff9990", 1.8, u-3,v-2,u,v,u+2,v-4);
        if (zufall()<.16) {
          for (const d of [-2,2]) {
            punkt(u+d,v-3,1.7,"#fff5de");
            punkt(u,v-3+d,1.7,"#fff5de");
          }
          punkt(u,v-3,1.6,"#ffad32");
        }
      }
    } else if (steg) {
      for (const v of [0,16,32]) {
        linie("#71253566",1.5,0,v+1,48,v+1);
        linie("#fff4c780",1,0,v+2,48,v+2);
        for (const u of [4,44]) punkt(u,v+8,1.1,"#5d324888");
        linie("#763f472c",1,9,v+9,17,v+6,27,v+7,39,v+5);
      }
    } else {
      if (!teppich) {
        linie("#48274a33",1.5,0,48,0,0,48,0);
        linie("#fff8df77",1,1,47,1,1,47,1);
      }
      if (n === 7) {
        linie("#ffffff88",3,6,30,30,6);
        linie("#ffffff66",1.5,12,30,27,15);
      } else if (n === 10) {
        for(let i=0;i<6;i++){
          const u=zufall()*40+4,v=zufall()*40+4;
          linie(i%2 ? "#ed628990" : "#ffffffac",2,u,v,u+3,v+2);
        }
      } else if (n === 2 || n === 8) {
        for (const u of [4,44]) for (const v of [4,44]) punkt(u,v,1.4,"#44305a4d");
        if (!(x%3 || z%3)) linie("#fff7da88",3,11,24,24,11,37,24,24,37,11,24);
      } else if (teppich || ((n === 1 || n === 4) && (x+z)%2) || !(x%3 || z%3)) {
        const gold = teppich ? "#ffc0678f" : n === 4 ? "#ffd19244" : "#fff7d487";
        linie(gold,1.3,24,8,40,24,24,40,8,24,24,8);
        linie(gold,3,24,17,24,31);
        linie(gold,3,17,24,31,24);
      } else if (n !== 4) {
        for (let i=0;i<8;i++) punkt(2+zufall()*44,2+zufall()*44,1+zufall(),i%2 ? "#fff8e076" : "#7e49301a");
      }
    }
  }
  function bauen(teile) {
    if(!og && spiel && (n===6||n===11))waldboden(g,n,radius);
    if (!og && n===12) beton(g,radius,teile);
    else if (!og && spiel && n!==4) wege(g,n,radius,teile);
    if(spiel){
      // Weiche Stand- und Lichtflecken bleiben auch ohne Echtzeitschatten sichtbar.
      const schritt=leinwand.width/breite;
      g.save();
      g.setTransform(schritt,0,0,schritt,leinwand.width/2,leinwand.height/2);
      if(n!==4 && og)muster(g,n,og,radius);
      else if(n!==4)intarsien(g,n);
      if(n===4){
        // Messingbordüre, eingewebte Rauten und Läufer vor den Zimmertüren.
        function teppich(x,z,w,h,farbe){
          g.fillStyle=farbe;g.fillRect(x-w/2,z-h/2,w,h);
          g.strokeStyle="#f7bd78";g.lineWidth=.04;
          for(const d of [.08,.16])g.strokeRect(x-w/2+d,z-h/2+d,w-2*d,h-2*d);
          for(const i of [-1,1])for(const j of [-1,1]){
            g.save();g.translate(x+i*(w/2-.32),z+j*(h/2-.32));g.rotate(Math.PI/4);
            g.strokeRect(-.086,-.086,.172,.172);g.restore();
          }
        }
        if(!og){
          teppich(-2.7,-2.8,2.28,2.34,"#175462");
          teppich(2.55,-3.1,2.04,2.39,"#702440");
          teppich(2.5,2.7,2.36,2.58,"#204553");
        }else if(og===1)for(const d of [-1,1]){
          teppich(d*2.7,-2.86,2.4,2.46,"#393256");
          teppich(d*8,radius-1.83,3.31,2.52,"#25485c");
        }
        if(og===2)for(const d of [-1,1]){
          g.fillStyle="#ffc156";
          for(let i=1-radius;i<radius;i++){
            g.fillRect(d*1.36,i-.3,.09,.55);g.fillRect(i-.3,d*1.36,.55,.09);
          }
        }
      }
      function fleck(x,z,r,farbe){
        const licht=g.createRadialGradient(x,z,0,x,z,r);
        licht.addColorStop(0,farbe);licht.addColorStop(1,farbe.slice(0,7)+"00");
        g.fillStyle=licht;
        g.fillRect(x-r,z-r,r*2,r*2);
      }
      for(const {x,z,typ} of teile){
        if(typ===-2)continue;
        const mauer=typ===-1||typ===-17||typ===-18;
        fleck(x+.16,z-.13,mauer?1.12:.87,mauer?"#211436ad":"#26133692");
        fleck(x,z,.58,"#1c0f2f91");
      }
      for(const {x,z,typ} of teile){
        if((typ===-17||typ===-18) && (x+z)%3===0 && [4,7,8,11].includes(n)){
          const a=typ===-17?0:.68,b=typ===-17?.68:0;
          for(const d of [-1,1]) fleck(x+d*a,z+d*b,1.42,n===4?"#ffad405d":"#62eaff52");
        }
        if(typ===-15||typ===-28&&[6,7,12].includes(n))fleck(x,z,1.5,"#ffc44f77");
      }
      tageslicht(g,n,radius,teile,og);
      g.restore();
    }
    const textur = new THREE.CanvasTexture(leinwand);
    textur.anisotropy=4;
    const geo=new THREE.PlaneGeometry(breite,breite,breite,breite);
    if(spiel && og!==2){
      // Je zwei Dreiecke pro Zelle. Beide Treppenschächte offen lassen.
      geo.setIndex(Array.from(geo.index.array).filter((_,i)=>{
        const k=Math.floor(i/6);
        return !lauf(k%breite-radius,Math.floor(k/breite)-radius);
      }));
    }
    const flaeche = new THREE.Mesh(geo,
      new THREE.MeshLambertMaterial({map:textur}));
    if(spiel && og!==2)wanderlicht(flaeche,n);
    flaeche.rotation.x = -Math.PI/2;
    flaeche.position.y = -.005;
    flaeche.receiveShadow = true;
    flaeche.userData.grenzen = new THREE.Box3().setFromObject(flaeche);
    return flaeche;
  }
  return {feld,bauen};
}
// Die Ränder folgen den Hauptachsen und Querwegen, ohne das Raster nachzuzeichnen.
function waldboden(g,n,r){
  const elfen=n===11,s=g.canvas.width/(2*r+1);
  let seed=n*997;
  const los=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  g.save();
  g.setTransform(s,0,0,s,g.canvas.width/2,g.canvas.height/2);
  function fleck(x,z,w,h,c){
    g.fillStyle=c;g.beginPath();g.ellipse(x,z,w,h,los()*3,0,Math.PI*2);g.fill();
  }
  g.fillStyle=elfen?"#38776a":"#82af50";
  g.fillRect(-r-1,-r-1,2*r+2,2*r+2);
  for(let i=0;i<r*r*8;i++){
    const x=(los()*2-1)*(r+.5),z=(los()*2-1)*(r+.5);
    fleck(x,z,.25+los()*.72,.17+los()*.38,i%2?"#dfee7e16":"#0c524427");
    if(i%3)continue;
    for(let j=0;j<3;j++)fleck(x+j*.05,z,.021,.095,j===1?"#daf57596":"#24512c69");
    if(i%12===0){
      for(const d of [-1,1]){
        fleck(x+d*.051,z,.044,.037,elfen?"#f4baff":"#fff9da");
        fleck(x,z+d*.051,.044,.037,elfen?"#f4baff":"#fff9da");
      }
      fleck(x,z,.034,.034,"#ffb937");
    }
  }
  const linien=[];
  for(let j=-Math.floor(r/6);j<=Math.floor(r/6);j++){
    for(const quer of [true,false]){
      const weg=new Path2D();
      const w=j?1.24:2.87;
      for(let i=-r-1;i<=r+1;i+=.25){
        const v=j*6+Math.sin(i*1.08+j)*.098+Math.cos(i*.73)*.067+los()*.058;
        weg.lineTo(quer?i:v,quer?v:i);
      }
      linien.push({weg,w});
    }
  }
  g.lineJoin="round";
  for(const [breite,c] of [[.34,"#24371440"],[.15,elfen?"#604879":"#987440"],[0,elfen?"#886ba3":"#dcb272"]]){
    g.strokeStyle=c;
    for(const {weg,w} of linien){g.lineWidth=w+breite;g.stroke(weg)}
  }
  for(let i=0;i<r*r*23;i++){
    const x=(los()*2-1)*r,z=(los()*2-1)*r;
    const rand=v=>Math.abs(v-Math.round(v/6)*6)-(Math.abs(v)<3?1.43:.62);
    const d=Math.min(rand(x),rand(z));
    if(d<-.12)fleck(x,z,.03+los()*.096,.025+los()*.057,i%3?"#6a3a3524":"#fffbc442");
    else if(d<.27){
      fleck(x,z,.164,.084,"#153c353d");
      fleck(x-.041,z-.026,.109,.069,i%3?"#78a649":"#b3bf60");
    }
  }
  g.restore();
}

// Die Wellen werden auf dem bestehenden Bodengitter berechnet. Keine zweite
// Bodenfläche, keine zusätzlichen Texturen und kein Flimmern an den Treppen.
function wanderlicht(flaeche,n){
  const uhr=flaeche.userData.zeit={value:0};
  const wasser=[0,5,7,9,12].includes(n),wald=[1,3,6,11].includes(n);
  const licht=wasser?[.065,.24,.27]:wald?[.29,.19,.065]:
    n===4?[.35,.135,.026]:n===8?[.044,.18,.35]:[.18,.11,.15];
  const material=flaeche.material;
  material.onBeforeCompile=shader=>{
    shader.uniforms.uZeit=uhr;
    shader.uniforms.uFarbe={value:new THREE.Vector3(...licht)};
    shader.uniforms.uWelle={value: new THREE.Vector3(...(wasser?[1.58,2.14,.83]:wald?[1.25,.89,.36]:[.69,1.21,.51]))};
    shader.vertexShader=`
      uniform float uZeit;
      uniform vec3 uWelle;
      varying float vSonne;
    `+shader.vertexShader.replace("#include <begin_vertex>",`
      #include <begin_vertex>
      vec2 p=position.xy*uWelle.xy;
      float t=uZeit*uWelle.z;
      float a=sin(p.x+.76*p.y+t+.58*sin(p.y-t));
      float b=cos(p.y-.49*p.x-t*.67+.93*sin(p.x+t*.4));
      vSonne=smoothstep(-1.25,1.85,a+b);
    `);
    shader.fragmentShader=`
      varying float vSonne;
      uniform vec3 uFarbe;
    `+shader.fragmentShader.replace("#include <map_fragment>",`
      #include <map_fragment>
      diffuseColor.rgb*=vec3(.91)+uFarbe*vSonne;
      diffuseColor.rgb+=.084*uFarbe*vSonne*vSonne;
    `);
  };
}
