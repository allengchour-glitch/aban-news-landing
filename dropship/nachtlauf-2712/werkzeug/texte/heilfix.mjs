// Heilaussagen in Beschreibungen ersetzen oder streichen. LIVE=1 schreibt. Sicherung heil-vorher.jsonl
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const O=JSON.parse(fs.readFileSync('heil_saetze.json','utf8'));const M=new Map();for(const l of fs.readFileSync('heilfix.txt','utf8').split('\n')){if(!l)continue;const i=l.indexOf('|');const [h,,s]=O[+l.slice(0,i)];if(!M.has(h))M.set(h,[]);M.get(h).push([s,l.slice(i+1)])}
const ent=s=>s.replace(/&/g,'&amp;');const Z={ok:0,weg:0,nicht:0,fehler:0};
for(const [h,L] of M){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id status title descriptionHtml seo{title description}}}',{h});if(!p||p.status!=='ACTIVE'){Z.weg++;continue}
 let d=p.descriptionHtml,sd=p.seo.description||'',t=0;for(const [a,b] of L.sort((x,y)=>y[0].length-x[0].length)){for(const x of new Set([a,ent(a)])){if(!d.includes(x))continue;t++;
   if(b)d=d.split(x).join(ent(b));else{const e=x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');d=d.replace(new RegExp('<li[^>]*>\\s*(?:<[^>]+>\\s*)*'+e+'\\s*(?:<\\/[^>]+>\\s*)*<\\/li>\\s*','g'),'').split(' '+x).join('').split(x+' ').join('').split(x).join('')}}
  if(sd.includes(a))sd=sd.split(a).join(b||'').replace(/ {2,}/g,' ').trim();else{const k=a.replace(/[.]$/,'');if(k.length>25&&sd.includes(k))sd=sd.split(k).join((b||'').replace(/[.]$/,'')).replace(/ {2,}|\. \./g,' ').trim()}}
 d=d.replace(/<p>\s*<\/p>/g,'').replace(/<ul[^>]*>\s*<\/ul>/g,'');if(d===p.descriptionHtml&&sd===(p.seo.description||'')){Z.nicht++;console.log('nicht gefunden',h);continue}
 if(!LIVE){Z.ok++;continue}fs.appendFileSync('heil-vorher.jsonl',JSON.stringify({h,...p})+'\n');const r=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id:p.id,descriptionHtml:d,seo:{title:p.seo.title||undefined,description:sd||p.title}}})).productUpdate;if(r.userErrors.length){Z.fehler++;console.log(h,r.userErrors[0].message)}else Z.ok++}
console.log(M.size,JSON.stringify(Z));
