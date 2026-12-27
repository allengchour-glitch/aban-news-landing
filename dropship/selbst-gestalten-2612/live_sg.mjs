import {g,lies} from './g.mjs';import {readFileSync} from 'fs';
const T='217034654087',B='/tmp/claude-0/s/427061884732/scratchpad/sg/';
const alt=['sections/luxe-clothing.liquid','sections/lx-home-hell.liquid','snippets/product-media-gallery-content.liquid','snippets/luxe-studio-navigation-link.liquid','templates/collection.luxe-gestalten.json'];
const o=await lies(T,alt);let ok=true;for(const f of alt){const g1=o[f]?.body?.content===readFileSync(B+'theme/'+f,'utf8');console.log('Basis',f,g1?'unverändert':'GEÄNDERT');ok&&=g1}
if(!ok)process.exit(2);
const main=(await g(`{themes(first:1,roles:[MAIN]){nodes{id name}}}`)).themes.nodes[0];console.log(main.name,main.id.endsWith(T));if(!main.id.endsWith(T))process.exit(3);
const schreib=async F=>{const r=await g(`mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}`,{t:`gid://shopify/OnlineStoreTheme/${T}`,f:F.map(f=>({filename:f,body:{type:'TEXT',value:readFileSync(B+'neu/'+f,'utf8')}}))});console.log(JSON.stringify(r.themeFilesUpsert));if(r.themeFilesUpsert.userErrors.length)process.exit(4)};
if(process.env.LIVE==='1'){
 await schreib(['sections/lx-gestalten.liquid','sections/luxe-clothing.liquid','snippets/product-media-gallery-content.liquid','sections/lx-home-hell.liquid','snippets/luxe-studio-navigation-link.liquid']);
 await new Promise(r=>setTimeout(r,2500));await schreib(['templates/collection.luxe-gestalten.json']);
 await new Promise(r=>setTimeout(r,2500));const N=['sections/lx-gestalten.liquid',...alt];const z=await lies(T,N);const n=(f,x)=>f.endsWith('.json')?JSON.stringify(JSON.parse(x.replace(/^\s*\/\*[\s\S]*?\*\//,''))):x;
 for(const f of N)console.log(f,n(f,z[f]?.body?.content??'{}')===n(f,readFileSync(B+'neu/'+f,'utf8'))?'GLEICH':'ABWEICHUNG');}
