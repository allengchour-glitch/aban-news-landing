// Live-Beschreibung als Text: node besch.mjs handle…   (nur lesend)
import {g} from '../tk/g.mjs';
for(const h of process.argv.slice(2)){const r=await g('query($h:String!){p:productByHandle(handle:$h){title status productType descriptionHtml seo{title description} category{fullName} options{name values}}}',{h});const p=r.p;if(!p){console.log('fehlt',h);continue}
console.log('##',h,'|',p.title,'|',p.status,'|',p.productType,'|',p.category?.fullName,'\nSEO',p.seo.title,'|',p.seo.description,'\n'+p.descriptionHtml.replace(/<\/(p|li|h\d|tr|summary)>/g,'\n').replace(/<[^>]+>/g,' ').replace(/[ \t]+/g,' ').replace(/\n\s*\n+/g,'\n').slice(0,+process.env.LEN||1800))}
