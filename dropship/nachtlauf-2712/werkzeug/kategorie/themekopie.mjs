// Kopiert Dateien vom aktiven Design in meine unveröffentlichte Testkopie: node hl/themekopie.mjs testnummer datei…
import {g} from '../../tk/g.mjs';const [T,...F]=process.argv.slice(2);
const N=(await g('{themes(first:30){nodes{id name role}}}')).themes.nodes;const m=N.find(x=>x.role==='MAIN'),t=N.find(x=>x.id.endsWith('/'+T));
if(!t||t.role!=='UNPUBLISHED'||!/Test/.test(t.name)){console.log('kein Testdesign');process.exit(1)}
const Q='query($i:ID!,$f:[String!]!){theme(id:$i){files(filenames:$f,first:50){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}';
const a=(await g(Q,{i:m.id,f:F})).theme.files.nodes,b=Object.fromEntries((await g(Q,{i:t.id,f:F})).theme.files.nodes.map(x=>[x.filename,x.checksumMd5]));
const U=a.filter(x=>b[x.filename]!==x.checksumMd5);console.log('verschieden',U.map(x=>x.filename).join(' '));
if(U.length&&process.env.LIVE==='1')console.log(JSON.stringify((await g('mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}',{i:t.id,f:U.map(x=>({filename:x.filename,body:{type:'TEXT',value:x.body.content}}))})).themeFilesUpsert));
