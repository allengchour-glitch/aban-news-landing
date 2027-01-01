// Neue Sperrgruppen gegen alle aktiven Artikel halten: node sperrprobe.mjs gruppe,gruppe
import {rechtSperre} from '../wtsg/automation/lib/recht_sperre.mjs';import fs from 'fs';import rl from 'readline';
const G=new Set((process.argv[2]||'').split(',').filter(Boolean));let n=0;const C={};
for await(const l of rl.createInterface({input:fs.createReadStream('frisch6.jsonl')})){const d=JSON.parse(l);n++;for(const x of rechtSperre({title:d.title,description:d.descriptionHtml})){if(G.size&&!G.has(x.kennung))continue;C[x.kennung]=(C[x.kennung]||0)+1;if(C[x.kennung]<=25)console.log(x.kennung,'|',d.handle.slice(0,58),'|',d.title)}}
console.log(n,C);
