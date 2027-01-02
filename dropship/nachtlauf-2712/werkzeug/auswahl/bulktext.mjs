// Alle aktiven Artikel mit Beschreibung: node hl/bulktext.mjs aus.jsonl   -> {h,id,t,ty,tg,d,o:[[name,[werte]]]}
import {g} from '../../tk/g.mjs';import {createWriteStream} from 'fs';import {createInterface} from 'readline';import {Readable} from 'stream';
const q='{products(query:"status:active"){edges{node{id handle title productType tags updatedAt descriptionHtml options{name optionValues{name}}}}}}';
let id=process.env.OP;if(!id){for(let i=0;;i++){const r=(await g('mutation($q:String!){b:bulkOperationRunQuery(query:$q){bulkOperation{id status} userErrors{message}}}',{q})).b;if(r.bulkOperation){id=r.bulkOperation.id;break}console.log(JSON.stringify(r.userErrors));if(i>40)process.exit(1);await new Promise(r=>setTimeout(r,30000))}}
console.log(id);let x;for(;;){x=(await g('query($i:ID!){n:node(id:$i){... on BulkOperation{status objectCount url errorCode}}}',{i:id})).n;if(x.status==='COMPLETED')break;if(/FAILED|CANCELED|EXPIRED/.test(x.status)){console.log(JSON.stringify(x));process.exit(1)}await new Promise(r=>setTimeout(r,15000))}
console.log('Objekte',x.objectCount);const W=createWriteStream(process.argv[2]);let n=0;
for await(const l of createInterface({input:Readable.fromWeb((await fetch(x.url)).body),crlfDelay:Infinity})){if(!l)continue;const o=JSON.parse(l);if(!o.handle)continue;W.write(JSON.stringify({h:o.handle,id:o.id,t:o.title,ty:o.productType,tg:o.tags,u:o.updatedAt,d:o.descriptionHtml,o:(o.options||[]).map(y=>[y.name,(y.optionValues||[]).map(v=>v.name)])})+'\n');n++}
await new Promise(r=>W.end(r));console.log('Artikel',n);
