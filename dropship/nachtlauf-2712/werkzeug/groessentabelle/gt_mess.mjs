import {g} from '../../tk/g.mjs';import fs from 'fs';
// Stichprobe: wie viele Mode-Artikel haben eine Grössentabelle im Text?
const L=JSON.parse(fs.readFileSync(process.argv[2]));const O=[];for(let i=0;i<L.length;i+=25){const a=L.slice(i,i+25);const d=await g('query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title descriptionHtml}}}',{i:a});for(const n of d.nodes)if(n)O.push({h:n.handle,t:n.title,d:n.descriptionHtml})}fs.writeFileSync(process.argv[3],JSON.stringify(O));console.log(O.length)
