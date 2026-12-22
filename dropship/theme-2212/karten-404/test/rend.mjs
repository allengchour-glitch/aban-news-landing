import {Liquid} from 'liquidjs'; import fs from 'fs';
export function motor(root,loc='de'){ const L=JSON.parse(fs.readFileSync(`${root}/locales/${loc}.json`,'utf8').replace(/^\s*\/\*[\s\S]*?\*\//,''));
 const strip=s=>s.replace(/{%-?\s*(doc|stylesheet|schema)\s*-?%}[\s\S]*?{%-?\s*end\1\s*-?%}/g,'');
 const e=new Liquid({globals:{},fs:{readFileSync:f=>strip(fs.readFileSync(f,'utf8')),readFile:async f=>strip(fs.readFileSync(f,'utf8')),existsSync:f=>fs.existsSync(f),exists:async f=>fs.existsSync(f),resolve:(r,f)=>`${root}/snippets/${f}.liquid`,contains:()=>true,containsSync:()=>true},relativeReference:false,dynamicPartials:true});
 e.registerFilter('t',k=>k.split('.').reduce((a,b)=>a?.[b],L)??k); e.registerFilter('money',v=>v==null?'':'CHF '+(v/100).toFixed(2)); e.registerFilter('money_with_currency',v=>'CHF '+(v/100).toFixed(2)+' CHF');
 return (tpl,ctx,g={})=>e.parseAndRenderSync(strip(tpl),ctx,{globals:{template:{name:'collection'},settings:{},request:{locale:{iso_code:loc}},routes:{search_url:loc=='de'?'/search':'/'+loc+'/search'},...g}});}
export const PR="{% render 'price', product_resource: p, show_sale_price_first: true %}";
