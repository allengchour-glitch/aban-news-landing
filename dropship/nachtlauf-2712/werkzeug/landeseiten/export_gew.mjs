// Alle Ausfuehrungen aktiver Artikel: node export_v.mjs ziel.jsonl (nur lesen)
import {g} from '../tk/g.mjs';import {createWriteStream} from 'fs';import {Readable} from 'stream';import {pipeline} from 'stream/promises';
const q='{products(query:"status:active"){edges{node{id handle title tags variants{edges{node{id title price position availableForSale sku inventoryItem{measurement{weight{value unit}}}}}}}}}}';
const r=(await g('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id status}userErrors{message}}}',{q})).bulkOperationRunQuery;if(r.userErrors.length){console.log('NEIN',JSON.stringify(r.userErrors));process.exit(1)}
const id=r.bulkOperation.id;console.log(id);for(let i=0;i<900;i++){const b=(await g('query($i:ID!){a:node(id:$i){... on BulkOperation{status objectCount url errorCode}}}',{i:id})).a;if(b.status==='COMPLETED'){const f=await fetch(b.url);await pipeline(Readable.fromWeb(f.body),createWriteStream(process.argv[2]));console.log('fertig',b.objectCount);break}if(/FAILED|CANCEL/.test(b.status)){console.log(JSON.stringify(b));break}await new Promise(r=>setTimeout(r,5000))}
process.exit(0)
