// Aktive Artikel je Menü-Kategorie: node hl/kataktiv.mjs ziel.json
import {g} from '../../tk/g.mjs';import fs from 'fs';const M=Object.keys(JSON.parse(fs.readFileSync('hl/menu.json')));const A={};let i=0;
async function w(){while(i<M.length){const h=M[i++];const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){legacyResourceId title productsCount{count}}}',{h});if(!c){A[h]={t:null};continue}
const d=await g('query($q:String!){n:productsCount(query:$q){count}}',{q:`collection_id:${c.legacyResourceId} AND status:active`});A[h]={t:c.title,n:c.productsCount.count,a:d.n.count}}}
await Promise.all([w(),w(),w(),w()]);fs.writeFileSync(process.argv[2],JSON.stringify(A));console.log(Object.keys(A).length);
