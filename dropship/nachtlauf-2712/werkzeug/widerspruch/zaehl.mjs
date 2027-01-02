import {g} from '../../tk/g.mjs';for(const q of process.argv.slice(2)){const r=await g('query($q:String!){productsCount(query:$q,limit:null){count}}',{q});console.log(q,r.productsCount.count)}
