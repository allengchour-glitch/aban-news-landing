// Alle aktiven Artikel mit Kategorie und Google-Feld: node hl/bulkkat.mjs aus.jsonl   -> {h,t,ty,k,i,g}
import {g} from '../../tk/g.mjs';import {createWriteStream} from 'fs';import {createInterface} from 'readline';import {Readable} from 'stream';
const q='{products(query:"status:active"){edges{node{id handle title productType tags category{id fullName} metafield(namespace:"mm-google-shopping",key:"google_product_category"){value}}}}}';
let id=process.env.OP;if(!id){for(let i=0;;i++){const r=(await g('mutation($q:String!){b:bulkOperationRunQuery(query:$q){bulkOperation{id status} userErrors{message}}}',{q})).b;if(r.bulkOperation){id=r.bulkOperation.id;break}console.log(JSON.stringify(r.userErrors));if(i>40)process.exit(1);await new Promise(r=>setTimeout(r,30000))}}
console.log(id);let x;for(;;){x=(await g('query($i:ID!){n:node(id:$i){... on BulkOperation{status objectCount url errorCode}}}',{i:id})).n;if(x.status==='COMPLETED')break;if(/FAILED|CANCELED|EXPIRED/.test(x.status)){console.log(JSON.stringify(x));process.exit(1)}await new Promise(r=>setTimeout(r,10000))}
console.log('Objekte',x.objectCount);const W=createWriteStream(process.argv[2]);let n=0;
for await(const l of createInterface({input:Readable.fromWeb((await fetch(x.url)).body),crlfDelay:Infinity})){if(!l)continue;const o=JSON.parse(l);if(!o.handle)continue;W.write(JSON.stringify({h:o.handle,t:o.title,ty:o.productType,tg:o.tags,k:o.category?.fullName||null,i:(o.category?.id||'').split('/').pop(),g:o.metafield?.value||null})+'\n');n++}
await new Promise(r=>W.end(r));console.log('Artikel',n);
