// Liest Name und Text frisch aus dem Shop: node hl/nn3_lese.mjs liste.json [von] [bis]
import fs from 'node:fs';import {g} from '../../tk/g.mjs';
const L=JSON.parse(fs.readFileSync(process.argv[2])).slice(+(process.argv[3]||0),+(process.argv[4]||999));
for(let i=0;i<L.length;i+=20){
  const t=L.slice(i,i+20);
  const q='{'+t.map((x,k)=>`a${k}:productByHandle(handle:${JSON.stringify(x.h)}){title status descriptionHtml productType}`).join(' ')+'}';
  const d=await g(q);const D=d.data||d;
  t.forEach((x,k)=>{const p=D['a'+k];if(!p)return console.log('FEHLT',x.h);
    const z=p.descriptionHtml.replace(/<li>/g,' • ').replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').replace(/🛡️.*/,'');
    console.log('#',p.title,'|',p.productType,'|',z.slice((x.zus||'').length>20?Math.max(0,(x.zus||'').length-5):0).slice(0,330))});
}
