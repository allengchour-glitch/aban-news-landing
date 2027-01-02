// aktuelle Titel, Typen, Schlagwörter und Kategorien aller Artikel, die schon einmal umbenannt wurden
import {g} from '../tk/g.mjs';import fs from 'fs';import readline from 'readline';
const I=new Set();for await(const l of readline.createInterface({input:fs.createReadStream('klein-vorher.jsonl')})){try{I.add(JSON.parse(l).id)}catch{}}
const A=[...I].filter(Boolean);console.log('Artikel',A.length);const w=fs.createWriteStream('titelstand.jsonl');let n=0;
const Q='query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status productType vendor tags}}}';
const P=[];for(let i=0;i<A.length;i+=200)P.push(A.slice(i,i+200));
async function eins(p){for(let v=0;v<8;v++){try{const d=await g(Q,{i:p});for(const x of d.nodes)if(x){w.write(JSON.stringify(x)+'\n');n++}return}catch(e){await new Promise(r=>setTimeout(r,2000*(v+1)))}}console.log('FEHLER Block')}
for(let i=0;i<P.length;i+=4)await Promise.all(P.slice(i,i+4).map(eins));await new Promise(r=>w.end(r));console.log('gelesen',n);
