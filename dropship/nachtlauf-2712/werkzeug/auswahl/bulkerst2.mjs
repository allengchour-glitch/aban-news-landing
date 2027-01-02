// Aus derselben Bulk-Datei: je Artikel alle Ausführungen mit Foto -> {h,id,t,ty,fu,v:[[Titel,bestellbar,Adresse]]}   OP=gid node hl/bulkerst2.mjs aus.jsonl
import {g} from '../../tk/g.mjs';import {createWriteStream} from 'fs';import {createInterface} from 'readline';import {Readable} from 'stream';
const x=(await g('query($i:ID!){n:node(id:$i){... on BulkOperation{status url}}}',{i:process.env.OP})).n;if(!x?.url)throw new Error('keine Datei');
const W=createWriteStream(process.argv[2]);let P=null,n=0;const aus=()=>{if(!P)return;P.v.sort((a,b)=>a[3]-b[3]);P.v=P.v.map(v=>v.slice(0,3));W.write(JSON.stringify(P)+'\n');n++};
for await(const l of createInterface({input:Readable.fromWeb((await fetch(x.url)).body),crlfDelay:Infinity})){if(!l)continue;const o=JSON.parse(l);if(o.handle){aus();P={h:o.handle,id:o.id,t:o.title,ty:o.productType,fu:o.featuredMedia?.image?.url||null,v:[]}}else if(P&&o.__parentId===P.id)P.v.push([o.title,o.availableForSale,o.image?.url||null,o.position])}
aus();await new Promise(r=>W.end(r));console.log('Artikel',n);
