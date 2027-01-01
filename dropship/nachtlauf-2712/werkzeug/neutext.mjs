// Titel, Text, Suchtext (und bei falschen Adressen neuer Handle mit Weiterleitung) setzen. LIVE=1 schreibt.
import {g} from './g.mjs';import {readFileSync,appendFileSync,existsSync} from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms));const G=async(q,v)=>{for(let i=0;i<90;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1200)}throw Error('gedrosselt')};
const LIVE=process.env.LIVE==='1',DAT=process.env.DAT||'neutext.json';const T=JSON.parse(readFileSync(DAT,'utf8'));const esc=x=>x.replace(/&(?!\w+;)/g,'&amp;').replace(/</g,'&lt;');
const L=new Set(existsSync('neutext-ledger.txt')?readFileSync('neutext-ledger.txt','utf8').split('\n').map(x=>x.split('\t')[0]):[]);let ok=0,f=0;
const Q='query($h:String!){p:productByHandle(handle:$h){id handle title descriptionHtml status seo{title description} translations(locale:"fr"){key value}}}';
await Promise.all([0,1,2,3].map(async k=>{for(let i=k;i<T.length;i+=4){const t=T[i];if(L.has(t.h))continue;try{const {p}=await G(Q,{h:t.h});if(!p){f++;console.log('fehlt',t.h);continue}
 const box=(p.descriptionHtml.match(/<div style="background:#f7faf7[\s\S]*?Sorglos shoppen[\s\S]*?<\/div>/)||[''])[0];const mark=[...new Set((p.descriptionHtml.match(/<!-- ls-var-v1 -->/g)||[]))].join('');const ver=[...p.descriptionHtml.matchAll(/<p class="ls-warnhinweis"[\s\S]*?<\/p>/g)].map(m=>m[0]).join('');
 const d=t.p.map(x=>`<p>${esc(x)}</p>`).join('\n')+`\n<h4>Auf einen Blick</h4>\n<ul>\n${t.l.map(x=>`<li>${esc(x)}</li>`).join('\n')}\n</ul>\n`+box+ver+mark;
 const se={title:t.st+' | LuxeStyle CH',description:t.m+' 30 Tage Rückgabe, TWINT und Rechnung.'};
 if(!LIVE){ok++;console.log(p.title,'=>',t.t,'| fr',p.translations.length,'| box',box.length,'| SEO',se.title.length,se.description.length);continue}
 appendFileSync('neutext-vorher.jsonl',JSON.stringify(p)+'\n');const inp={id:p.id,title:t.t,descriptionHtml:d,seo:se};if(t.neu){inp.handle=t.neu;inp.redirectNewHandle=true}
 const r=(await G('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{handle title} userErrors{message}}}',{p:inp})).productUpdate;if(r.userErrors.length){f++;console.log('FEHLER',t.h,r.userErrors[0].message);continue}
 if(p.translations.length){const k=p.translations.map(x=>x.key).filter(x=>/^(title|body_html|meta_title|meta_description)$/.test(x));if(k.length){const e=(await G('mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:["fr"]){userErrors{message}}}',{i:p.id,k})).translationsRemove;if(e.userErrors.length)console.log('FR',t.h,e.userErrors[0].message)}}
 const n=(await G(Q,{h:r.product.handle})).p;if(n.title===t.t&&n.descriptionHtml.includes(esc(t.p[0]).slice(0,60))&&n.seo.description===se.description){ok++;appendFileSync('neutext-ledger.txt',t.h+'\t'+r.product.handle+'\n')}else{f++;console.log('ABWEICHUNG',t.h)}
 }catch(e){f++;console.log('X',t.h,e.message.slice(0,120))}}}));console.log('ok',ok,'Fehler',f);
