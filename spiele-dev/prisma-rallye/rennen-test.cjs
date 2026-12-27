const R=require("../../js/prisma-rallye/kern.js"),D=require("../../js/prisma-rallye/strecken.js");
for(const n of Object.keys(D)){const S=R.strecke(D[n]);const f=[...Array(8)].map((_,i)=>({kart:Object.keys(R.KARTS)[i%6],ki:{klug:.35+i*.09,lage:(i%3)-1,grund:1,zug:0}}));const z=R.neu({strecke:S,fahrer:f,saat:5});let t0=Date.now(),e={};while(z.t<240&&z.karts.some(k=>!k.fertig)){for(const x of R.schritt(z))e[x.a]=(e[x.a]||0)+1;}
const k=z.karts;console.log(n.padEnd(13),k.map(a=>a.fertig?a.fertig.toFixed(0):"--"+a.runde).join(" "),"Rd",Math.min(...k.map(a=>a.bestrunde||99)).toFixed(1),"Wand",k.reduce((a,b)=>a+b.zahl.wand,0),"Sturz",k.reduce((a,b)=>a+b.zahl.sturz,0),"Turbo",e.turbo||0,"richtig",e.richtig||0,"falsch",e.falsch||0,"dreher",e.dreher||0,"trick",e.trick||0,Date.now()-t0+"ms");}
/* Prüfung: auch gespiegelt müssen alle acht Karts ins Ziel kommen */
let rot = 0;
for (const n of Object.keys(D)) for (const def of [D[n], D.spiegel(D[n])]) {
  const S = R.strecke(def), z = R.neu({ strecke: S, saat: 9, fahrer: [...Array(8)].map((_, i) => ({ kart: Object.keys(R.KARTS)[i % 6], ki: { klug: 0.35 + i * 0.09, lage: (i % 3) - 1, grund: 1, zug: 0 } })) });
  while (z.t < 240 && z.karts.some(k => !k.fertig)) R.schritt(z);
  const offen = z.karts.filter(k => !k.fertig).length; if (offen) { rot++; console.log("ROT", n, def === D[n] ? "" : "gespiegelt", offen, "Karts nicht im Ziel"); }
}
console.log(rot ? rot + " Rennen rot" : "alle 24 Rennen gut"); process.exit(rot ? 1 : 0);
