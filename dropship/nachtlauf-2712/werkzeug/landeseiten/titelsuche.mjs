// Aktive Artikel mit einem Wort im Titel: node titelsuche.mjs "DIY" aus.json
import {g} from '../tk/g.mjs';import fs from 'node:fs';const [w,o]=process.argv.slice(2);let c=null;const O=[];
for(;;){const d=await g('query($q:String!,$c:String){p:products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{handle title}}}',{q:`status:active title:${w}*`,c});const p=(d.data||d).p;O.push(...p.nodes);if(!p.pageInfo.hasNextPage)break;c=p.pageInfo.endCursor}
fs.writeFileSync(o,JSON.stringify(O));console.log(w,O.length);
