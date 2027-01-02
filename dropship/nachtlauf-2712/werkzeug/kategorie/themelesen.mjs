// Liest Dateien aus dem aktiven Design (nur lesend): node hl/themelesen.mjs ziel-ordner datei…
import fs from 'node:fs';import {g} from '../../tk/g.mjs';
const [z,...F]=process.argv.slice(2);fs.mkdirSync(z,{recursive:true});
const t=(await g('{themes(first:1,roles:[MAIN]){nodes{id name updatedAt}}}')).themes.nodes[0];console.log(t.id,t.name,t.updatedAt);
const d=await g('query($i:ID!,$f:[String!]!){theme(id:$i){files(filenames:$f,first:50){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',{i:t.id,f:F});
for(const x of d.theme.files.nodes){fs.writeFileSync(z+'/'+x.filename.replace(/\//g,'__'),x.body.content||'');console.log(x.filename,x.checksumMd5,(x.body.content||'').length)}
