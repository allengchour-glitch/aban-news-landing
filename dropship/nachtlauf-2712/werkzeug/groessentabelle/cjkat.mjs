import {cjToken} from '../../cjw/lib/cj_token.mjs';import fs from 'fs';const T=await cjToken();
const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/getCategory',{headers:{'CJ-Access-Token':T}})).json();fs.writeFileSync('hl/cjkat.json',JSON.stringify(r));console.log(r.code,r.pointsInfo,JSON.stringify(r.data).slice(0,500))
