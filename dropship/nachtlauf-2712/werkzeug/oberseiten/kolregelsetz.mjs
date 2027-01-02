// Regeln einer automatischen Kategorie setzen: node kolregelsetz.mjs plan.json (LIVE=1 schreibt; alte Regeln in kolregel-vorher.jsonl)
// plan = [{h, alle:true, regeln:[["TAG","EQUALS","sort-x"],["TITLE","CONTAINS","leine"]], wieKanaele:"andere-kategorie"?}]
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const Q='query($h:String!){k:collectionByHandle(handle:$h){id title productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}} resourcePublicationsV2(first:30){nodes{isPublished publication{id}}}}}';
 const {k}=await g(Q,{h:j.h});if(!k){console.log('fehlt',j.h);continue}console.log(j.h,k.title,k.productsCount.count,JSON.stringify(k.ruleSet));
 if(j.regeln)console.log('  neu',j.alle===false?'ODER':'UND',j.regeln.map(r=>r.join(' ')).join(' | '));const o=j.wieKanaele?(await g(Q,{h:j.wieKanaele})).k:null;const P=o?o.resourcePublicationsV2.nodes.filter(x=>x.isPublished).map(x=>x.publication.id):[];if(P.length)console.log('  Kanäle',P.length);
 if(!LIVE)continue;fs.appendFileSync('kolregel-vorher.jsonl',JSON.stringify({h:j.h,k})+'\n');
 if(j.regeln){const r=(await g('mutation($i:CollectionInput!){collectionUpdate(input:$i){job{id done} userErrors{message}}}',{i:{id:k.id,ruleSet:{appliedDisjunctively:j.alle===false,rules:j.regeln.map(([column,relation,condition])=>({column,relation,condition}))}}})).collectionUpdate;console.log('  Regel',JSON.stringify(r.userErrors),JSON.stringify(r.job))}
 if(P.length){const r=(await g('mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}',{i:k.id,p:P.map(x=>({publicationId:x}))})).publishablePublish;console.log('  Kanäle',JSON.stringify(r.userErrors))}}
