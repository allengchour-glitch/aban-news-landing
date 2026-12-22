#!/usr/bin/env node
/**
 * shop_autopilot.mjs — autonome Shop-Wartung in EINEM Lauf.
 *
 * Automatisiert die wiederkehrenden Aufgaben, die sonst jede Session von Hand laufen:
 *   1) SEO-AUTOFIX     — LX-SEO-OHNE-MARKE-2112 (21.12.2026, dropship/GOOGLE-TITEL-2112.md): ein LEERER seo.title ist KEIN Defekt —
 *                        Shopify speichert null, wenn SEO-Titel = Produkttitel; Google & YouTube nimmt dann den Produkttitel, das Theme
 *                        hängt « – LuxeStyle» im <title> selbst an. Früher schrieb der Autopilot hier «clip(titel,57) | LuxeStyle» + eine
 *                        Werbe-Beschreibung (WELCOME10) — das hat den Shop-Zusatz in den Google-Titel und Werbetext in die Google-Beschreibung
 *                        gebracht (Richtlinien 6324415/6324468). Jetzt: nur Produkttitel > 70 Zeichen bekommen einen SEO-Titel
 *                        (an der Wortgrenze gekürzt, ohne Marke, ohne «…»), die vorhandene Meta-Beschreibung bleibt unverändert.
 *                        Diese Marke schaltet automation/seo_titel.mjs + seo_titel_grenze.py auf «ohne Zusatz» um (git show origin/main).
 *   2) BILD-QA         — meldet Produkte mit FAILED-Medien (kein Auto-Fix, nur Report).
 *   3) HEALTH-REPORT   — Kennzahlen (aktive Produkte, ohne SEO, FAILED-Bilder, Bestellungen 30 T).
 *   4) DIGEST          — optionaler Telegram-Tagesreport (wenn TELEGRAM_BOT_TOKEN/CHAT_ID gesetzt).
 *
 * No-op-sicher: ohne gültigen Shopify-Token passiert nichts. DRY ist Default, LIVE=1 schreibt.
 *
 * ENV: SHOPIFY_SHOP=au3j0y-hq.myshopify.com
 *      + SHOPIFY_ADMIN_TOKEN   ODER   SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET
 *      TASK=all|seo|images|health   (Default all)
 *      SCAN=250            (wie viele zuletzt geänderte Produkte gescannt werden)
 *      LIVE=1             (schreibt; sonst Trockenlauf)
 *      TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID  (optional, für Digest)
 */
const SHOP    = process.env.SHOPIFY_SHOP || '';
const TOK_ST  = process.env.SHOPIFY_ADMIN_TOKEN || '';
const CID     = process.env.SHOPIFY_CLIENT_ID || '';
const CSECRET = process.env.SHOPIFY_CLIENT_SECRET || '';
const LIVE    = process.env.LIVE === '1';
const TASK    = (process.env.TASK || 'all').toLowerCase();
const SCAN    = Math.min(parseInt(process.env.SCAN || '250', 10), 2000);
const API     = '2026-01';

async function getToken(){
  if(!(CID && CSECRET) && TOK_ST) return TOK_ST;
  if(SHOP && CID && CSECRET){
    const r = await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({client_id:CID,client_secret:CSECRET,grant_type:'client_credentials'})});
    const j = await r.json().catch(()=>({})); return j.access_token || '';
  }
  return TOK_ST || '';
}
async function gql(token, query, variables){
  const r = await fetch(`https://${SHOP}/admin/api/${API}/graphql.json`,{method:'POST',
    headers:{'Content-Type':'application/json','X-Shopify-Access-Token':token},
    body:JSON.stringify({query, variables})});
  const j = await r.json();
  if(j.errors) throw new Error('GraphQL: '+JSON.stringify(j.errors).slice(0,300));
  return j.data;
}
const clip=(s,n)=>s.length>n?s.slice(0,n-1).replace(/[\s\-–,:]+$/,'')+'…':s;
const gqstr=s=>String(s).replace(/\\/g,'\\\\').replace(/"/g,'\\"').replace(/\n/g,' ');
const stripE=s=>String(s).replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2190}-\u{21FF}\u{2B00}-\u{2BFF}️‍]/gu,'').replace(/\s{2,}/g,' ').trim();

// LX-SEO-OHNE-MARKE-2112: SEO-Titel nur für Produkttitel > 70 Zeichen — an der Wortgrenze gekürzt (dieselbe Regel wie
// automation/seo_titel.mjs kuerzen), OHNE Marke und OHNE «…»; die Meta-Beschreibung bleibt, wie sie ist (kein Werbetext).
export function kuerzen(s, n = 70) {
  s = String(s || '').replace(/\s+/g, ' ').trim();
  if (s.length <= n) return s;
  let k = s.slice(0, n + 1);
  for (const z of ['. ', ' · ', ' – ', ', ']) {
    const i = k.lastIndexOf(z);
    if (i > n * 0.6) { k = k.slice(0, i + (z === '. ' ? 1 : 0)); break; }
  }
  if (k.length > n) k = k.slice(0, k.lastIndexOf(' ') > 0 ? k.lastIndexOf(' ') : n);
  k = k.replace(/[\s,;:–\-·|(]+$/u, '');
  if ((k.match(/\(/g) || []).length > (k.match(/\)/g) || []).length) k = k.slice(0, k.lastIndexOf('(')).replace(/[\s,;:–\-·|]+$/u, '');
  return k.trim();
}
export function seoFor(p){
  const t = stripE(p.title);
  if (t.length <= 70) return null;                                  // leer = Produkttitel: nichts zu tun
  return { title: kuerzen(t, 70), desc: (p.seo && p.seo.description) || '' };
}

// zuletzt geänderte Produkte scannen
async function scanProducts(token, n){
  const out=[]; let cur=null;
  while(out.length<n){
    const d = await gql(token, `query($c:String){ products(first:100, after:$c, sortKey:UPDATED_AT, reverse:true, query:"status:active"){ pageInfo{hasNextPage endCursor} nodes{ id title vendor productType seo{title description} media(first:10){ nodes{ status } } } } }`, {c:cur});
    out.push(...d.products.nodes);
    if(!d.products.pageInfo.hasNextPage) break;
    cur = d.products.pageInfo.endCursor;
  }
  return out.slice(0,n);
}

async function main(){
  const report = { ts:new Date().toISOString(), shop:SHOP, live:LIVE, task:TASK };
  if(!SHOP){ console.log('no-op: kein SHOPIFY_SHOP gesetzt.'); return report; }
  const token = await getToken();
  if(!token){ console.log('no-op: kein gültiger Shopify-Token (App installiert? Scope write_products?).'); return report; }

  // Health-Basiszahlen
  if(TASK==='all'||TASK==='health'){
    // limit:null + precision (22.09.): ohne limit deckelt productsCount bei 10'000 und meldet AT_LEAST — die Zahl stand
    // monatelang als «aktiv» im Bericht und im Berater-Prompt (wahr: 51'326).
    const d = await gql(token, `{ active: productsCount(limit:null, query:"status:active"){count precision} orders: ordersCount(query:"created_at:>${new Date(Date.now()-30*864e5).toISOString().slice(0,10)}"){count} }`);
    report.activeProducts = d.active.precision === 'EXACT' ? d.active.count : `≥${d.active.count}`;
    report.orders30d = d.orders.count;
  }

  // Produkt-Scan (für SEO + Bild-QA)
  let prods=[];
  if(TASK==='all'||TASK==='seo'||TASK==='images'){ prods = await scanProducts(token, SCAN); report.scanned = prods.length; }

  // 1) SEO-Autofix
  if(TASK==='all'||TASK==='seo'){
    const missing = prods.filter(p=>!(p.seo&&p.seo.title) && seoFor(p));   // LX-SEO-OHNE-MARKE-2112: nur Titel > 70
    report.missingSeo = missing.length;
    report.leerOk = prods.filter(p=>!(p.seo&&p.seo.title)).length - missing.length;
    if(LIVE && missing.length){
      let fixed=0;
      for(let i=0;i<missing.length;i+=25){
        const chunk=missing.slice(i,i+25);
        const parts=chunk.map((p,j)=>{ const s=seoFor(p);
          return `p${j}: productUpdate(input:{id:"${p.id}", seo:{title:"${gqstr(s.title)}", description:"${gqstr(s.desc)}"}}){ product{id} userErrors{message} }`; });
        const d=await gql(token, `mutation{ ${parts.join(' ')} }`);
        fixed += Object.values(d).filter(v=>v.product).length;
      }
      report.seoFixed = fixed;
    }
  }

  // 2) Bild-QA (nur Report)
  if(TASK==='all'||TASK==='images'){
    const failed = prods.filter(p=>p.media&&p.media.nodes.some(m=>m.status==='FAILED'));
    report.failedImages = failed.length;
    report.failedImageIds = failed.slice(0,20).map(p=>p.id.split('/').pop());
  }

  console.log(JSON.stringify(report,null,2));

  // 4) Telegram-Digest (optional)
  const TG=process.env.TELEGRAM_BOT_TOKEN, CH=process.env.TELEGRAM_CHAT_ID;
  if(TG&&CH){
    const msg=[`🤖 LuxeStyle Autopilot ${report.ts.slice(0,16).replace('T',' ')}`,
      report.activeProducts!=null?`📦 ${report.activeProducts} aktive Produkte · 🛒 ${report.orders30d} Bestellungen/30T`:'',
      report.missingSeo!=null?`🔎 SEO fehlte: ${report.missingSeo}${report.seoFixed!=null?` → ${report.seoFixed} gefixt`:' (DRY)'}`:'',
      report.failedImages!=null?`🖼️ FAILED-Bilder: ${report.failedImages}`:''].filter(Boolean).join('\n');
    await fetch(`https://api.telegram.org/bot${TG}/sendMessage`,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({chat_id:CH,text:msg})}).catch(()=>{});
  }
  return report;
}
if (process.argv.includes('--test')) {
  const faelle = [[{ title: 'Haustier Leine', seo: { title: null, description: 'Leine aus Nylon.' } }, null],
    [{ title: 'Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen (Schmetterlingsform) für Rücken- und Seitenschläfer', seo: { title: null, description: 'Kissen.' } },
     { title: 'Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen', desc: 'Kissen.' }],
    [{ title: 'Multifunktionaler Herren-Armbanduhr mit Sonne Mond Stern Kalender, wasserdicht bis 30 m und Leuchtzeigern', seo: null },
     { title: 'Multifunktionaler Herren-Armbanduhr mit Sonne Mond Stern Kalender', desc: '' }]];
  let f = 0;
  for (const [p, soll] of faelle) {
    const ist = seoFor(p);
    if (JSON.stringify(ist) !== JSON.stringify(soll) || (ist && (/LuxeStyle|…|WELCOME10/.test(ist.title + ist.desc) || ist.title.length > 70))) { f++; console.log('❌', p.title, ist); }
  }
  console.log(f ? `${f} Fehler` : `✅ ${faelle.length}/${faelle.length} SEO-Fälle (ohne Marke, ohne Werbetext)`);
  process.exit(f ? 1 : 0);
} else {
  main().catch(e=>{ console.error('Fehler:', e.message); process.exit(0); });
}
