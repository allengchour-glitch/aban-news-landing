// Offline-CLI: Eingabedaten lesen, Protokoll prüfen und neue Berichte ohne Überschreiben erzeugen.
import fs from 'node:fs';import crypto from 'node:crypto';import {qualityReport} from './daytrading_quality.js';
const[,,input,output]=process.argv;
if(!input||!output)throw Error('Aufruf: node daytrading_quality_start.js daten.json neuer-bericht.json');
const bytes=fs.readFileSync(input),data=JSON.parse(bytes),report=qualityReport(data.markets);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
report.inputSha256=sha(bytes);report.source=data.source;report.fetchedAt=data.fetched_at;
report.codeSha256=Object.fromEntries(['daytrading_kern.js','daytrading_vergleich.js','daytrading_quality.js'].map(name=>[name,sha(fs.readFileSync(new URL(name,import.meta.url)))]));
fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({from:report.from,to:report.to,minutes:report.minutesPerMarket,selected:report.folds.map(({fold,symbol,selected,testNet,stressNet})=>({fold,symbol,selected,testNet,stressNet})),results:report.results.map(({symbol,strategy,count,net,stressNet,status})=>({symbol,strategy,count,net,stressNet,status}))},null,2));
