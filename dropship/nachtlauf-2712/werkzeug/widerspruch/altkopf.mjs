// Alter Textkopf und Punkte kompakt: node hl/altkopf.mjs liste.json > datei
import {g} from '../../tk/g.mjs';import {readFileSync} from 'fs';import {kopfteil} from '../kopfteil.mjs';const J=JSON.parse(readFileSync(process.argv[2],'utf8'));const R=[];let n=0;
await Promise.all([0,1].map(async()=>{while(n<J.length){const k=n++,j=J[k];const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title descriptionHtml options{name optionValues{name}}}}',{h:j.h});if(!p){R[k]=`${j.h} FEHLT`;continue}
const [kopf,,rest]=kopfteil(p.descriptionHtml,null);const t=kopf.replace(/<[^>]+>/g,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim();const pu=[...rest.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x=>x[1].replace(/<[^>]+>/g,'').trim()).filter(x=>/\d|material|aus /i.test(x)&&!/rückgabe|lieferung/i.test(x));
R[k]=`${j.n} ${j.t} ## ${t.slice(0,260)} ## ${pu.join(' ; ').slice(0,170)}`}}));console.log(R.join('\n'))
