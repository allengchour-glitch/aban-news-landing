// 16 Artikeltexte (DE + FR), Suchtexte, zwei Sammlungstexte, Seite «Selbst gestalten». Trockenlauf ohne LIVE=1. Sicherung: dropship/selbst-gestalten-2612/sicherung/texte.json
import {g} from './g.mjs';import {readFileSync,writeFileSync} from 'fs';
const B='/tmp/claude-0/s/427061884732/scratchpad/sg/';const LIVE=process.env.LIVE==='1';const N=JSON.parse(readFileSync(B+'texte/neu.json'));const ALT=Object.fromEntries(JSON.parse(readFileSync(B+'produkte.json')).map(p=>[p.handle,p]));
const nur=process.env.NUR?.split(',');const fehler=[];const norm=x=>(x??'').replace(/\s+/g,' ').replace(/> </g,'><').trim();
const E=(o,w)=>{const u=Object.values(o)[0]?.userErrors??[];if(u.length){fehler.push(w+': '+JSON.stringify(u));console.log('FEHLER',w,JSON.stringify(u))}};
const digests=async id=>Object.fromEntries((await g(`query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}`,{i:id})).translatableResource.translatableContent.map(x=>[x.key,x.digest]));
for(const [h,n] of Object.entries(N)){if(nur&&!nur.includes(h))continue;
 const jetzt=(await g(`query($i:ID!){product(id:$i){descriptionHtml seo{title description} status}}`,{i:n.id})).product;
 if(jetzt.descriptionHtml!==ALT[h].descriptionHtml&&norm(jetzt.descriptionHtml)!==norm(n.de)){console.log('ÜBERSPRUNGEN, seit der Sicherung geändert:',h);fehler.push(h+' geändert');continue}
 if(!LIVE){console.log('trocken',h,jetzt.status,n.de.length,n.fr.length);continue}
 const seo={title:n.seo_t??jetzt.seo.title,description:n.seo_d};
 E(await g(`mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}`,{p:{id:n.id,descriptionHtml:n.de,seo}}),h);
 const d=await digests(n.id);const tr=[{locale:'fr',key:'body_html',value:n.fr,translatableContentDigest:d.body_html}];
 if(n.fr_titel)tr.push({locale:'fr',key:'title',value:n.fr_titel,translatableContentDigest:d.title});
 if(n.fr_mt&&d.meta_title)tr.push({locale:'fr',key:'meta_title',value:n.fr_mt,translatableContentDigest:d.meta_title});
 if(n.fr_md&&d.meta_description)tr.push({locale:'fr',key:'meta_description',value:n.fr_md,translatableContentDigest:d.meta_description});
 const vor=(await g(`query($i:ID!){product(id:$i){translations(locale:"fr"){key value outdated}}}`,{i:n.id})).product.translations;for(const k of ['meta_title','meta_description','title'])if(!tr.some(x=>x.key===k)){const v=vor.find(x=>x.key===k&&x.outdated);if(v&&d[k])tr.push({locale:'fr',key:k,value:v.value,translatableContentDigest:d[k]})}
 E(await g(`mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}`,{i:n.id,t:tr}),h+' fr');
 const z=await g(`query($i:ID!){product(id:$i){descriptionHtml seo{title description} translations(locale:"fr"){key value outdated}}}`,{i:n.id});
 const ed=x=>(x.match(/<div class="lspod-designer[^>]*><\/div>\s*<script[\s\S]*?<\/script>/)||[''])[0];
 const f=Object.fromEntries(z.product.translations.map(x=>[x.key,x]));
 const ok=[ed(z.product.descriptionHtml)===ed(ALT[h].descriptionHtml)&&ed(ALT[h].descriptionHtml)!=='',z.product.descriptionHtml.includes(n.de.match(/<h3>(.*?)<\/h3>/)[1]),z.product.seo.description===n.seo_d,ed(f.body_html?.value??'')===ed(ALT[h].descriptionHtml),f.body_html?.outdated===false];
 console.log(ok.every(Boolean)?'OK  ':'PRÜFEN',h,ok.map(Number).join(''));if(!ok.every(Boolean))fehler.push(h+' '+ok.join())}
console.log('Fehler:',fehler);
