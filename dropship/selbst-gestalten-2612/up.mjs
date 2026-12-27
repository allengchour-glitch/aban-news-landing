import {g,lies} from './g.mjs';import {readFileSync} from 'fs';import {createHash} from 'crypto';
const [,,T,...F]=process.argv;const Z='/tmp/claude-0/s/427061884732/scratchpad/sg/neu/';
const th=await g(`query($i:ID!){theme(id:$i){name role processing}}`,{i:`gid://shopify/OnlineStoreTheme/${T}`});console.log(JSON.stringify(th.theme));
if(th.theme.role==='MAIN'&&process.env.LIVE!=='1'){console.log('MAIN nur mit LIVE=1');process.exit(2)}
const files=F.map(f=>({filename:f,body:{type:'TEXT',value:readFileSync(Z+f,'utf8')}}));
const r=await g(`mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}`,{t:`gid://shopify/OnlineStoreTheme/${T}`,f:files});
console.log(JSON.stringify(r.themeFilesUpsert));
await new Promise(r=>setTimeout(r,2500));const o=await lies(T,F);
for(const f of F){const c=o[f]?.body?.content??'';const soll=readFileSync(Z+f,'utf8');const n=x=>f.endsWith('.json')?JSON.stringify(JSON.parse(x.replace(/^\s*\/\*[\s\S]*?\*\//,''))):x;console.log(f,n(c)===n(soll)?'GLEICH':'ABWEICHUNG '+c.length+'/'+soll.length)}
