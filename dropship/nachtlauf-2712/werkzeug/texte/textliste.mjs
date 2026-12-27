// Welche Produkte aendern sich (lokale Daten)?
import fs from 'fs';import {html,text,setzeUml,UMLAUTFALSCH} from './vokabel_regeln.mjs';import {abgeschnitten} from './seotext.mjs';const UML=JSON.parse(fs.readFileSync('umlaut.json','utf8'));setzeUml(UML);
const uml=t=>{let s=t;for(const [a,b] of UMLAUTFALSCH)s=s.replace(a,b);return s.replace(/(?<![\p{L}\d])\p{L}*(?:ae|oe|ue|Ae|Oe|Ue)\p{L}*/gu,w=>UML[w]??w)};
const S=new Map();for(const l of fs.readFileSync('seo.jsonl','utf8').split('\n'))if(l){const p=JSON.parse(l);S.set(p.handle,p)}
const H=new Set();const Z={text:0,titel:0,seo:0,ab:0};const T=[];for(const [h,p] of S){const d=p.seo.description||'';if(uml(p.title)!==p.title){Z.titel++;H.add(h);T.push(p.title+' => '+uml(p.title))}if(d&&abgeschnitten(d)){Z.ab++;H.add(h)}else if(text(d)!==d||uml(p.seo.title||'')!==(p.seo.title||'')){Z.seo++;H.add(h)}}
for(const l of fs.readFileSync('texte.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);if(!S.has(p.handle))continue;const kind=/baby|kinder|m[aä]dchen|jungen/i.test(p.title+' '+(p.productType||''));if(html(p.descriptionHtml,p.productType||'',kind)!==p.descriptionHtml){Z.text++;H.add(p.handle)}}
fs.writeFileSync('textfix_liste.json',JSON.stringify([...H]));console.log(H.size,Z);console.log(T.join(' ¦ '));
