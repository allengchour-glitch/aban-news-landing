// SEO-Felder aller aktiven Produkte, Sammlungstexte, Seiten und Artikel lesen (nur lesen)
import {g} from '../tk/g.mjs';import {writeFileSync,createWriteStream} from 'fs';import {Readable} from 'stream';import {pipeline} from 'stream/promises';
const s=ms=>new Promise(r=>setTimeout(r,ms));
const Q=`{products(query:"status:active"){edges{node{id handle title seo{title description}}}}}`;
const r=await g('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id status} userErrors{message}}}',{q:Q});console.log(JSON.stringify(r).slice(0,300));
const id=r.bulkOperationRunQuery.bulkOperation?.id;if(!id)process.exit(1);
for(let i=0;i<200;i++){await s(4000);const {n}=await g('query($id:ID!){n:node(id:$id){... on BulkOperation{status objectCount url errorCode}}}',{id});if(i%5===0)console.log(n.status,n.objectCount);if(n.status==='COMPLETED'){const x=await fetch(n.url);await pipeline(Readable.fromWeb(x.body),createWriteStream('seo.jsonl'));console.log('fertig',n.objectCount);break}if(['FAILED','CANCELED'].includes(n.status)){console.log(n);break}}
