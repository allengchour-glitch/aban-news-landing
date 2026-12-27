import {g} from '../tk/g.mjs';import fs from 'fs';
const S={};for(const l of fs.readFileSync('gptkol.txt','utf8').trim().split('\n')){const [u,s,w]=l.split(' | ');const h=decodeURIComponent(u.replace(/^\/fr/,'')).split('/')[2];S[h]=S[h]||{s:0,w:0};S[h].s+=+s;S[h].w+=+w}
const H=Object.entries(S).sort((a,b)=>b[1].s-a[1].s).slice(0,170);const O=[];
for(const [h,v] of H){const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id title descriptionHtml productsCount{count} seo{title description}}}',{h});if(!c){O.push({h,...v,fehlt:1});continue}const t=c.descriptionHtml.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();O.push({h,...v,t:c.title,n:c.productsCount.count,wort:t.split(' ').length,kauf:/So wählst du|Kaufhilfe|Worauf achten|worauf es ankommt/i.test(t),text:t,html:c.descriptionHtml,seo:c.seo})}
fs.writeFileSync('kolwort.json',JSON.stringify(O));for(const o of O)console.log(o.s,o.w,o.h,'|',o.t,'|',o.n,'|',o.wort,o.kauf?'KAUF':'');process.exit(0)
