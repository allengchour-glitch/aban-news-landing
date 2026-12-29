import {lauf} from "./etagen.mjs?v=13";
import { wege } from "./kulisse.mjs?v=10";
import { beton } from "./werft.mjs?v=8";
// Eine Textur pro Insel. Alle Muster entstehen einmal beim Kartenwechsel.
export function pflaster(n, radius, spiel) {
  const breite = 2 * radius + 1;
  const leinwand = document.createElement("canvas");
  leinwand.width = leinwand.height = breite > 24 ? 2048 : 1024;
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
    if (n===12) return;
    g.setTransform(k, 0, 0, k, (x + radius) * 48 * k, (z + radius) * 48 * k);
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
    if (n===12) beton(g,radius,teile);
    else if (spiel) wege(g,n,radius,teile);
    const textur = new THREE.CanvasTexture(leinwand);
    textur.anisotropy=4;
    const geo=new THREE.PlaneGeometry(breite,breite,breite,breite);
    if(spiel){
      // Je zwei Dreiecke pro Zelle. Beide Treppenschächte offen lassen.
      geo.setIndex(Array.from(geo.index.array).filter((_,i)=>{
        const k=Math.floor(i/6);
        return !lauf(k%breite-radius,Math.floor(k/breite)-radius);
      }));
    }
    const flaeche = new THREE.Mesh(geo,
      new THREE.MeshLambertMaterial({map:textur}));
    flaeche.rotation.x = -Math.PI/2;
    flaeche.position.y = -.005;
    flaeche.receiveShadow = true;
    flaeche.userData.grenzen = new THREE.Box3().setFromObject(flaeche);
    return flaeche;
  }
  return {feld,bauen};
}
