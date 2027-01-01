// Zuordnung aus blockplan.mjs in eine Datei je Ratgeber (Schluessel: Handle) schreiben
import fs from 'fs';const s=fs.readFileSync('blockplan.mjs','utf8');
const M=s.match(/const M=`([\s\S]*?)`;/)[1];const X=(0,eval)('('+s.match(/const X=(\{[\s\S]*?\});\nconst GESCH/)[1]+')');const GESCH=new Set(JSON.parse('['+s.match(/new Set\(\[([\d,]+)\]\)/)[1]+']'));
const Q=JSON.parse(fs.readFileSync('arttexte.json','utf8'));const B=Q.filter(q=>q.isPublished!==false&&(q.text||'').includes('<!-- lx-produkte -->'));
const FEST={1:'seide|satin',5:'reise|adapter|organizer|koffer',139:'reise|adapter|organizer|koffer',33:'french press|kaffeebereiter',72:'stroh|strandtasche',77:'trikot',101:'trikot'};
const LAB={'aroma-diffuser-holz':['Aroma-Diffuser in Holzoptik',"Diffuseurs d'arômes aspect bois"],pool:['Pool und Schwimmen','Piscine et baignade'],strand:['Strandtaschen und Strand','Sacs de plage et plage'],'widerstandsbaender-sets':['Widerstandsbänder-Sets','Sets de bandes de résistance'],'controller-bluetooth-kabellos':['Kabellose Controller','Manettes sans fil'],'lautsprecher-outdoor-wasserdicht':['Wasserdichte Lautsprecher','Enceintes étanches'],'velolichter-frontlichter':['Velo-Frontlichter','Éclairages avant pour vélo'],'kabellos-laden-mehrfach':['Kabellose Ladestationen','Stations de charge sans fil']};
const O={};for(const z of M.split('|')){const [n,...k]=z.split(' ');const i=+n,x=X[i]||{},kat=k.map(y=>y.replace('=',''));const e={titel:B[i].title,kategorien:kat};
 if(k[0].startsWith('='))e.passt=FEST[i];if(x.p)e.passt=x.p.source.replace('resin|PLA','resin|\\bPLA\\b');if(x.m)e.nicht=x.m.source.replace('PU|','\\bPU\\b|').replace('UT-','\\bUT-').replace('Woll|Sauna','\\bWoll|Sauna');if(i===77||i===101)e.nicht='rad|velo';if(x.max)e.max=x.max;if(GESCH.has(i))e.geschenk=true;if(i===23)e.max=30;
 if(LAB[kat[0]])e.link={de:LAB[kat[0]][0],fr:LAB[kat[0]][1]};O[B[i].handle]=e}
console.log(Object.keys(O).length,Object.values(O).filter(e=>e.passt).length,'mit Muster');
fs.mkdirSync('../wtsg/dropship/ratgeber-listen',{recursive:true});
fs.writeFileSync('../wtsg/dropship/ratgeber-listen/zuordnung.json','{\n'+Object.entries(O).map(([h,e])=>'  '+JSON.stringify(h)+': '+JSON.stringify(e)).join(',\n')+'\n}\n');
