// Bilder nach Galerie-Index zum Loesen vormerken: node weg_idx.mjs ziel.json handle:0,3,5[:erst] …  → Auftrag fuer bildweg.mjs
import {g} from '../tk/g.mjs';import fs from 'fs';const O=[];
for(const a of process.argv.slice(3)){const [h,w,e]=a.split(':');const {p}=await g('query($h:String!){p:productByHandle(handle:$h){media(first:50){nodes{id}}}}',{h});const M=p.media.nodes.map(m=>m.id.split('/').pop());const W=w?w.split(',').map(i=>M[+i]).filter(Boolean):[];O.push({h,weg:W,...(e?{erst:M[+e]}:{})})}
fs.writeFileSync(process.argv[2],JSON.stringify(O));console.log(O.length);
