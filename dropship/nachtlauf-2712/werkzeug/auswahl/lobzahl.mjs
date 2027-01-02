import {mess} from '../lobputz.mjs';import {createReadStream} from 'fs';import {createInterface} from 'readline';import fs from 'fs';
const C={},W=fs.createWriteStream(process.argv[3]);let n=0;
for await(const l of createInterface({input:createReadStream(process.argv[2]),crlfDelay:Infinity})){const d=JSON.parse(l);const m=mess(d.d||'');n++;const k=m.lob===0?'0':m.lob<3?'1-2':m.lob<6?'3-5':'6+';C[k]=(C[k]||0)+1;W.write(JSON.stringify({h:d.h,ty:d.ty,lob:m.lob,leer:m.leer,n:m.n,pl:m.pl,len:m.roh.length})+'\n')}
await new Promise(r=>W.end(r));console.log(n,C);
