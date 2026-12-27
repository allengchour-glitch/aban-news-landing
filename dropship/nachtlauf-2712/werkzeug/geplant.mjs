import {g} from '../tk/g.mjs';import fs from 'fs';
const L=fs.readFileSync('geplant.txt','utf8').trim().split('\n').map(z=>{const [d,t,h]=z.split(' ');return {z:d+' '+t,h}});let n=0;
for(let i=0;i<L.length;i+=25){const T=L.slice(i,i+25);const q='{'+T.map((x,j)=>`a${j}:products(first:6,query:"handle:${x.h}*"){nodes{handle title status tags}}`).join(' ')+'}';const r=await g(q);
T.forEach((x,j)=>{const N=r['a'+j].nodes.filter(p=>p.handle.startsWith(x.h));const a=N.filter(p=>p.status==='ACTIVE');n++;if(!N.length)console.log('FEHLT  ',x.z,x.h);else if(!a.length)console.log('NICHT AKTIV',x.z,x.h,'|',N[0].title,'|',N[0].tags.filter(t=>/nicht|sperr|recht|rueck/i.test(t)).join(','));else if(N.length>1&&a.length<N.length)console.log('gemischt',x.z,N.map(p=>p.handle+':'+p.status).join(' '));else if(a.some(p=>p.tags.some(t=>/rueckhol|lizenz|nicht-/i.test(t))))console.log('Hinweis',x.z,x.h,a[0].tags.filter(t=>/rueckhol|lizenz|nicht-/i.test(t)).join(','))})}
console.log('geprueft',n);
