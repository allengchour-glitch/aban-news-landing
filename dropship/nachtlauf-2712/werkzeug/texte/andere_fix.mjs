// Ratgeber, Seiten, Sammlungen: falsche Umlaute, Fehluebersetzungen, abgeschnittene Kurztexte. LIVE=1 schreibt.
import fs from 'fs';import {g} from '../tk/g.mjs';import {text,setzeUml,UMLAUTFALSCH} from './vokabel_regeln.mjs';import {abgeschnitten,neu} from './seotext.mjs';const LIVE=process.env.LIVE==='1';const UML=JSON.parse(fs.readFileSync('umlaut.json','utf8'));setzeUml(UML);
const Z={text:0,sd:0,ok:0,fehler:0};const n=s=>s.replace(/\s+/g,' ');
for(const l of fs.readFileSync('andere.jsonl','utf8').split('\n')){if(!l)continue;const x=JSON.parse(l);if(x.art!=='sammlung'&&!x.isPublished)continue;const b=x.descriptionHtml??x.body??'';
 // Textknoten einzeln, Leerraum unveraendert, Skripte und Stile auslassen
 const teile=b.split(/(<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<[^>]+>)/);let anders=[];const b2=teile.map(t=>{if(!t||t[0]==='<')return t;const q=x.art==='sammlung'?text(t,'Mode'):t;if(n(q)===n(t))return t;anders.push([n(t).slice(0,240),n(q).slice(0,240)]);return q}).join('');
 let sd=x.seo?.description??x.sd?.value??'';let sd2=sd;if(sd&&/(?:…|\.\.\.)$/.test(sd.trim())){sd2=neu(sd,b,x.title);if(/^.{0,140}✓ Ehrliche Tipps/.test(sd2)||sd2.length<70){const p=neu('x …',b,x.title);sd2=p}}sd2=text(sd2||sd,'Mode').replace(/&amp;/g,'&').replace(/^[^\p{L}\d]+/u,'').replace(/ 🎁\.|🌸\.| 🌿\./gu,'.');
 if(b2===b&&sd2===sd)continue;if(b2!==b)Z.text++;if(sd2!==sd)Z.sd++;
 if(!LIVE){for(const [a,q] of anders.slice(0,2)){let i=0;while(i<a.length&&a[i]===q[i])i++;console.log(x.art,x.handle,'|',a.slice(Math.max(0,i-30),i+45),'=>',q.slice(Math.max(0,i-30),i+45))}if(sd2!==sd)console.log('  SD',sd2);continue}
 fs.appendFileSync('andere-vorher.jsonl',l+'\n');let r;
 if(x.art==='sammlung'){r=(await g('mutation($c:CollectionInput!){r:collectionUpdate(input:$c){userErrors{message}}}',{c:{id:x.id,descriptionHtml:b2,seo:{title:x.seo.title,description:sd2}}})).r}
 else if(x.art==='seite'){r=(await g('mutation($id:ID!,$p:PageUpdateInput!){r:pageUpdate(id:$id,page:$p){userErrors{message}}}',{id:x.id,p:{body:b2,...(sd2!==sd?{metafields:[{namespace:'global',key:'description_tag',type:'single_line_text_field',value:sd2}]}:{})}})).r}
 else{r=(await g('mutation($id:ID!,$p:ArticleUpdateInput!){r:articleUpdate(id:$id,article:$p){userErrors{message}}}',{id:x.id,p:{body:b2,...(sd2!==sd?{metafields:[{namespace:'global',key:'description_tag',type:'single_line_text_field',value:sd2}]}:{})}})).r}
 if(r.userErrors.length){Z.fehler++;console.log('FEHLER',x.handle,r.userErrors[0].message)}else Z.ok++}
console.log(JSON.stringify(Z));
