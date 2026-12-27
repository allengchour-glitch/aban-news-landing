// Französische Texte eintragen: LIVE=1 node frtext.mjs liste.json   [{h, t:{title?,body_html?,meta_title?,meta_description?}, o?:{"Blau":"Bleu"}}] · Digest frisch gelesen, danach zurückgelesen
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const Z={ok:0,fehler:0,fehlt:0,auswahl:0};
const dig=async i=>Object.fromEntries((await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}',{i})).t.translatableContent.map(x=>[x.key,x.digest]));
const reg=async(i,t)=>{const u=(await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',{i,t})).translationsRegister.userErrors;if(u.length)throw new Error(JSON.stringify(u).slice(0,200))};const N=s=>s.replace(/\s+/g,' ').trim();
for(const j of J){try{const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id options{id name optionValues{id name}}}}',{h:j.h});if(!p){Z.fehlt++;console.log('fehlt',j.h);continue}
 const d=await dig(p.id);const t=Object.entries(j.t).filter(([k])=>d[k]).map(([key,value])=>({locale:'fr',key,value,translatableContentDigest:d[key]}));if(t.length<Object.keys(j.t).length)console.log('ohne Quelle:',Object.keys(j.t).filter(k=>!d[k]).join(),j.h);
 const o=[];if(j.o)for(const q of p.options){if(j.o[q.name])o.push([q.id,j.o[q.name]]);for(const v of q.optionValues)if(j.o[v.name])o.push([v.id,j.o[v.name]])}
 if(!LIVE){Z.ok++;Z.auswahl+=o.length;continue}
 await reg(p.id,t);for(const [i,w] of o){const e=await dig(i);await reg(i,[{locale:'fr',key:'name',value:w,translatableContentDigest:e.name}]);Z.auswahl++}
 const r=(await g('query($i:ID!){p:product(id:$i){translations(locale:"fr"){key value outdated}}}',{i:p.id})).p.translations;const gut=t.every(x=>r.some(y=>y.key===x.key&&!y.outdated&&N(y.value)===N(x.value)));if(gut)Z.ok++;else{Z.fehler++;console.log('PRÜFEN',j.h)}}catch(e){Z.fehler++;console.log(j.h,e.message.slice(0,160))}}
console.log(JSON.stringify(Z));
