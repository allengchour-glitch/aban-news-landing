// Franzoesisch fuer einzelne Artikel: node frsetzen.mjs plan.json (LIVE=1) plan: [{id, t, b, o:{de:fr}, w:{de:fr}}]
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';let ok=0,f=0;
const reg=async(id,tr)=>{const r=(await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',{i:id,t:tr})).translationsRegister;if(r.userErrors.length){f++;console.log(id,r.userErrors[0].message)}else ok++};
const dig=async id=>Object.fromEntries((await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest value}}}',{i:id})).t.translatableContent.map(x=>[x.key,x]));
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const i='gid://shopify/Product/'+j.id;const {p}=await g('query($i:ID!){p:product(id:$i){handle options{id name optionValues{id name}}}}',{i});const d=await dig(i);
const T=[];if(j.t)T.push({key:'title',value:j.t,locale:'fr',translatableContentDigest:d.title.digest});if(j.b)T.push({key:'body_html',value:j.b,locale:'fr',translatableContentDigest:d.body_html.digest});
const off=p.options.flatMap(o=>o.optionValues.map(v=>v.name)).filter(n=>!j.w[n]);console.log(p.handle.slice(0,40),'Werte ohne FR:',off.length,off.slice(0,3));if(!LIVE)continue;
if(T.length)await reg(i,T);for(const o of p.options){if(j.o[o.name]){const x=await dig(o.id);await reg(o.id,[{key:'name',value:j.o[o.name],locale:'fr',translatableContentDigest:x.name.digest}])}for(const v of o.optionValues)if(j.w[v.name]){const x=await dig(v.id);await reg(v.id,[{key:'name',value:j.w[v.name],locale:'fr',translatableContentDigest:x.name.digest}])}}}
console.log({ok,f});process.exit(0)
