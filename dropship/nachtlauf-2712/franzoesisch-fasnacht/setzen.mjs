// Französisch für 120 Fasnachtsartikel eintragen (Titel, Text, Suchtitel, Suchtext, Auswahl). LIVE=1 ; Trockenlauf ohne. Digest frisch gelesen.
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync('fr.json','utf8'));const S=Object.fromEntries(JSON.parse(fs.readFileSync('shop.json','utf8')).map(p=>[p.id,p]));const Z={ok:0,anders:0,fehler:0,auswahl:0};
const ON={'Grösse':'Taille','Design':'Motif'};const wert=v=>{const m=v.match(/^(\d+) bis (\d+) Jahre$/);return m?`${m[1]} à ${m[2]} ans`:v==='Einheitsgrösse'?'Taille unique':null};
const reg=async(i,t)=>{const u=(await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',{i,t})).translationsRegister.userErrors;if(u.length)throw new Error(JSON.stringify(u).slice(0,200))};
const dig=async i=>Object.fromEntries((await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}',{i})).t.translatableContent.map(x=>[x.key,x.digest]));
let n=0;await Promise.all([0,1].map(async()=>{while(n<J.length){const j=J[n++];try{const {p}=await g('query($i:ID!){p:product(id:$i){title descriptionHtml status options{id name optionValues{id name}}}}',{i:j.id});
 if(p.title!==S[j.id].title||p.descriptionHtml!==S[j.id].descriptionHtml){Z.anders++;console.log('geändert',j.h);continue}
 const d=await dig(j.id);const t=Object.entries(j.t).filter(([k])=>d[k]).map(([key,value])=>({locale:'fr',key,value,translatableContentDigest:d[key]}));if(t.length<4)console.log('nur',t.length,j.h);
 const o=[];for(const q of p.options){if(q.name==='Title')continue;if(ON[q.name])o.push([q.id,ON[q.name]]);for(const v of q.optionValues){const w=wert(v.name);if(w)o.push([v.id,w])}}
 if(!LIVE){Z.ok++;Z.auswahl+=o.length;continue}
 await reg(j.id,t);for(const [i,w] of o){const e=await dig(i);await reg(i,[{locale:'fr',key:'name',value:w,translatableContentDigest:e.name}]);Z.auswahl++}
 const r=(await g('query($i:ID!){p:product(id:$i){translations(locale:"fr"){key value outdated}}}',{i:j.id})).p.translations;const gut=t.every(x=>r.some(y=>y.key===x.key&&!y.outdated&&y.value.replace(/\s+/g,' ')===x.value.replace(/\s+/g,' ')));if(gut)Z.ok++;else{Z.fehler++;console.log('PRÜFEN',j.h)}}catch(e){Z.fehler++;console.log(j.h,e.message.slice(0,160))}}}));console.log(JSON.stringify(Z));
