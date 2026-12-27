// Welche Artikel haben eine franzoesische Fassung? node artfr.mjs -> artfr.json {id:{outdated,len}}
import {g} from '../tk/g.mjs';import fs from 'fs';
const O={};let c=null,n=0;
do{const r=await g('query($c:String){t:translatableResources(first:50,after:$c,resourceType:ARTICLE){pageInfo{hasNextPage endCursor} nodes{resourceId translatableContent{key digest} translations(locale:"fr"){key value outdated}}}}',{c});
 for(const x of r.t.nodes){n++;const b=x.translations.find(t=>t.key==='body_html');if(b)O[x.resourceId]={outdated:b.outdated,len:b.value.length,v:b.value,digest:x.translatableContent.find(t=>t.key==='body_html')?.digest,t:x.translations.find(t=>t.key==='title')?.value}}
 c=r.t.pageInfo.hasNextPage?r.t.pageInfo.endCursor:null}while(c);
fs.writeFileSync('artfr.json',JSON.stringify(O));console.log('Artikel',n,'mit FR-Text',Object.keys(O).length,'veraltet',Object.values(O).filter(x=>x.outdated).length);
