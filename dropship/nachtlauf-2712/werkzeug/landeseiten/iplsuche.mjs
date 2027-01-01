import { g } from '../tk/g.mjs';
// alle aktiven Artikel mit dem Wort IPL / Radiofrequenz im Text oder Titel
for (const q of ['status:active AND IPL','status:active AND Lichtimpuls*','status:active AND Radiofrequenz','status:active AND Xenon']) {
  let c=null,n=0; const out=[]; for(let i=0;i<6;i++){ const r=await g('query($q:String!,$c:String){products(first:100,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{handle title descriptionHtml tags}}}',{q,c}); for(const p of r.products.nodes){const t=(p.title+' '+p.descriptionHtml.replace(/<[^>]+>/g,' ')); const m=t.match(/.{0,50}(?<!\p{L})(IPL|Lichtimpuls\p{L}*|Radiofrequenz\p{L}*|Xenon\p{L}*)(?!\p{L}).{0,50}/u); if(m) out.push(p.handle+' | '+p.title+' | …'+m[0].replace(/\s+/g,' ')+'…');} if(!r.products.pageInfo.hasNextPage)break; c=r.products.pageInfo.endCursor; }
  console.log('###',q,out.length); out.slice(0,40).forEach(x=>console.log(x)); }
