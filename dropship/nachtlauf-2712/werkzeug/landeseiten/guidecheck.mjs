// Alle Menü-Kategorien frisch lesen: Text, Veröffentlichung, Zahl; alle Verweise in den Texten prüfen. Ausgabe guidecheck.json
import { g } from '../tk/g.mjs'; import fs from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms)); const G=async(q,v)=>{for(let i=0;i<60;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1500)}throw Error('gedrosselt')};
const pub=(await G('{publications(first:20){nodes{id name catalog{title}}}}')).publications.nodes; const OS=pub.find(p=>/Online Store|Onlineshop/i.test((p.name||'')+(p.catalog?.title||'')))?.id; console.log('Kanal',OS);
const M=(await G('{menus(first:30){nodes{handle title items{title url type resourceId items{title url type resourceId items{title url type resourceId items{title url type resourceId}}}}}}}')).menus.nodes;
const H=new Map(); const walk=(it,pf)=>{for(const x of it||[]){const m=(x.url||'').match(/\/collections\/([^/?#]+)/); if(m&&m[1]!=='all')H.set(decodeURIComponent(m[1]),[...pf,x.title].join(' > ')); walk(x.items,[...pf,x.title]);}};
for(const m of M) if(m.handle==='main-menu'||/haupt/i.test(m.handle)) walk(m.items,[]);
console.log('Menü-Kategorien',H.size);
const hs=[...H.keys()],O={};
for(let i=0;i<hs.length;i+=12){const t=hs.slice(i,i+12);const r=await G('{'+t.map((h,j)=>`a${j}:collectionByHandle(handle:"${h}"){handle title descriptionHtml seo{title description} productsCount{count} updatedAt pub:publishedOnPublication(publicationId:"${OS}")}`).join(' ')+'}');t.forEach((h,j)=>{const c=r['a'+j];O[h]=c?{...c,pfad:H.get(h)}:{handle:h,fehlt:1,pfad:H.get(h)}});}
// Verweise
const Z={};for(const h in O){for(const m of (O[h].descriptionHtml||'').matchAll(/href="([^"]+)"/g)){(Z[m[1]]??=[]).push(h)}}
const lk=Object.keys(Z);const B=[];
for(const l of lk){const m=l.replace(/^https?:\/\/(www\.)?luxestyle\.ch/,'').match(/^\/(collections|products|pages|blogs\/[^/]+)\/([^/?#]+)/);if(!m){B.push([l,'andere Art']);continue}
 const h=decodeURIComponent(m[2]);
 if(m[1]==='collections'){if(O[h]&&!O[h].fehlt){if(!O[h].pub)B.push([l,'nicht veröffentlicht']);continue}const {c}=await G(`query($h:String!){c:collectionByHandle(handle:$h){id pub:publishedOnPublication(publicationId:"${OS}") productsCount{count}}}`,{h});if(!c)B.push([l,'fehlt']);else if(!c.pub)B.push([l,'nicht veröffentlicht']);else if(!c.productsCount.count)B.push([l,'leer'])}
 else if(m[1]==='products'){const {p}=await G(`query($h:String!){p:productByHandle(handle:$h){status pub:publishedOnPublication(publicationId:"${OS}")}}`,{h});if(!p)B.push([l,'fehlt']);else if(p.status!=='ACTIVE'||!p.pub)B.push([l,'Artikel '+p.status])}
 else if(m[1]==='pages'){const r=await G('query($q:String!){pages(first:3,query:$q){nodes{handle isPublished}}}',{q:'handle:'+h});const p=r.pages.nodes.find(x=>x.handle===h);if(!p)B.push([l,'Seite fehlt']);else if(!p.isPublished)B.push([l,'Seite nicht veröffentlicht'])}
 else {const r=await G('query($q:String!){articles(first:5,query:$q){nodes{handle isPublished}}}',{q:'handle:'+h});const p=r.articles.nodes.find(x=>x.handle===h);if(!p)B.push([l,'Artikel (Blog) fehlt']);else if(!p.isPublished)B.push([l,'Blog nicht veröffentlicht'])}
}
fs.writeFileSync('guidecheck.json',JSON.stringify({O,Z,B}));
console.log('Verweise',lk.length,'Befunde',B.length);for(const [l,w] of B)console.log(w,l,'←',Z[l].slice(0,8).join(', '));
console.log('fehlende Kategorien',hs.filter(h=>O[h].fehlt).join(', '));console.log('nicht veröffentlicht',hs.filter(h=>!O[h].fehlt&&!O[h].pub).join(', '));
