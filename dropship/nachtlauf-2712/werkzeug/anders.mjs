import {g} from '../tk/g.mjs';import fs from 'fs';const H=[];for(const f of process.argv.slice(3))H.push(...JSON.parse(fs.readFileSync(f,'utf8')));const o=[];
for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status descriptionHtml}}',{h});if(p&&p.status==='ACTIVE')o.push(JSON.stringify(p));else console.log('nicht aktiv',h,p?.status)}
fs.writeFileSync(process.argv[2],o.join('\n')+'\n');console.log(H.length,o.length);
