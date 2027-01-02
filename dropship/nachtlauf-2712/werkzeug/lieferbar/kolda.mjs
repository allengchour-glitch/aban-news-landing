// Gibt es die Zielkategorien, sind sie gefüllt und selbst keine Weiterleitung? node kolda.mjs handle…   (nur lesend)
import {g} from '../tk/g.mjs';
for(const h of process.argv.slice(2)){const r=await g(`{c:collectionByHandle(handle:${JSON.stringify(h)}){title productsCount{count}} u:urlRedirects(first:3,query:${JSON.stringify('path:/collections/'+h)}){nodes{path target}}}`);console.log(h,'|',r.c?.title,'|',r.c?.productsCount?.count,'|',(r.u.nodes||[]).filter(x=>x.path==='/collections/'+h).map(x=>x.target).join(' '))}
