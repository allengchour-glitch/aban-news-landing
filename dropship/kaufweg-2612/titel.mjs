import {g} from './g.mjs';import fs from 'node:fs';
const P=JSON.parse(fs.readFileSync('titel_plan.json')),N=+process.argv[2]||0,L='titel_ledger.jsonl';const done=new Set(fs.existsSync(L)?fs.readFileSync(L,'utf8').split('\n').filter(Boolean).map(x=>JSON.parse(x).id):[]);
const W=P.filter(p=>!done.has(p.id)).slice(0,N);let ok=0,ab=0,i=0,stop=false;
const eins=async p=>{const c=(await g(`{product(id:"${p.id}"){title seo{title description} status}}`)).product;if(!c||c.seo.title!==p.alt||c.status!=='ACTIVE'){fs.appendFileSync(L,JSON.stringify({id:p.id,s:'uebersprungen'})+'\n');return}
 const u=(await g(`mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{seo{title description}} userErrors{message}}}`,{p:{id:p.id,seo:{title:p.neu,description:c.seo.description}}})).productUpdate;
 const s=u.product?.seo;const gut=!u.userErrors.length&&(s.title===p.neu||(s.title===null&&p.neu===c.title))&&s.description===c.seo.description;if(gut)ok++;else{ab++;console.log('ABWEICHUNG',p.handle,JSON.stringify(u));if(ab>3)stop=true}fs.appendFileSync(L,JSON.stringify({id:p.id,s:gut?'ok':'abweichung'})+'\n')};
await Promise.all([1,2,3,4].map(async()=>{while(i<W.length&&!stop){const p=W[i++];for(let v=0;v<6;v++){try{await eins(p);break}catch(e){if(v==5||!/THROTTLED|fetch|429|50\d/i.test(e.message)){ab++;console.log('FEHLER',p.handle,e.message.slice(0,150));if(ab>3)stop=true;break}await new Promise(r=>setTimeout(r,1500*(v+1)))}}}}));
console.log('ok',ok,'abweichung',ab,'offen',P.length-done.size-W.length,stop?'GESTOPPT':'');
