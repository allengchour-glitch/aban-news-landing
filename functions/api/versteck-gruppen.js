// Kurzlebiges Verzeichnis. Die öffentliche Adresse ergibt sich aus dem
// geheimen Schlüssel des Gastgebers. Private Räume haben einen anderen Präfix.
const prefix="versteck:offen:v1:", frist=180000;
const antwort=(daten,status=200)=>Response.json(daten,{status,headers:{"Cache-Control":"no-store"}});
const clients=new Map(), gestartet=new Map();
let minute=0, schreiben=Promise.resolve();
async function adresse(schluessel){
  const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(schluessel));
  return Array.from(new Uint8Array(hash,0,16),x=>x.toString(16).padStart(2,"0")).join("");
}
const phasen=["platz","verstecken","jagd","ende","paar","wartet"];
function gueltig(d){
  if(d.gruppenname!==undefined && (typeof d.gruppenname!=="string"||d.gruppenname.length>22||/[<>&\p{Cc}\p{Cf}]/u.test(d.gruppenname)))return false;
  if(d.logo!==undefined && (!Number.isInteger(d.logo)||d.logo<0||d.logo>5))return false;
  return (d.spiel===undefined || typeof d.spiel==="string" && /^[a-z-]{2,32}$/.test(d.spiel)) && phasen.includes(d.phase) && Array.isArray(d.namen) && d.namen.length>0 &&
    d.namen.length<=12 && d.namen.every(n=>typeof n==="string" && n.trim() &&
      n.length<=16 && !/[<>&\p{Cc}\p{Cf}]/u.test(n));
}
export async function onRequest({request,env}){
  const h=request.headers,origin=new URL(request.url).origin;
  if(request.method!=="POST")return antwort({},405);
  if(h.get("Origin")!==origin)return antwort({},403);
  if(h.get("Content-Type")!=="application/json"||h.has("Content-Encoding"))return antwort({},415);
  const laenge=Number(h.get("Content-Length"));
  if(!request.body||laenge>1536)return antwort({},413);
  const reader=request.body.getReader(),bytes=new Uint8Array(1536);
  let pos=0,d;
  for(;;){
    const {done,value}=await reader.read();
    if(done)break;
    if(pos+value.length>bytes.length){reader.cancel().catch(()=>{});return antwort({},413)}
    bytes.set(value,pos);pos+=value.length;
  }
  try{d=JSON.parse(new TextDecoder().decode(bytes.subarray(0,pos)))}catch{return antwort({},400)}
  if(!d||!["liste","melden","ende"].includes(d.art))return antwort({},400);
  const liste=d.art==="liste",jetzt=Date.now();
  if(!liste && (typeof d.key!=="string" || !/^[a-f0-9]{32}$/.test(d.key) ||
    (d.art==="melden"&&!gueltig(d))))return antwort({},400);
  const slot=Math.floor(jetzt/60000);
  if(slot!==minute){clients.clear();gestartet.clear();minute=slot}
  const ip=h.get("CF-Connecting-IP")||"lokal", verbrauch=(clients.get(ip)||0)+(liste?1:4);
  if(verbrauch>120||clients.size>=4096)return antwort({},429);
  clients.set(ip,verbrauch);
  const kv=env.RIFT_KV, cache=globalThis.caches?.default;
  if(!kv)return antwort({},503);
  const url=k=>origin+"/api/versteck-gruppen?stand="+k;
  const lies=async k=>(await cache?.match(url(k)))?.json();
  const merke=(k,v,dauer)=>cache?.put(url(k),Response.json(v,{headers:{"Cache-Control":"public, max-age="+dauer}}));
  try{
    if(liste){
      let fern=await lies("fern");
      if(!fern){
        const seite=await kv.list({prefix,limit:100}).catch(()=>({keys:[]}));
        fern=seite.keys.map(k=>k.metadata).filter(Boolean);
        await merke("fern",fern,60);
      }
      const nah=await lies("nah")||{},alle=new Map();
      for(const g of [...fern,...Object.values(nah)]){
        if(g.bis>jetzt && !(alle.get(g.id)?.bis>g.bis))alle.set(g.id,g);
      }
      const gruppen=[...alle.values()].filter(gueltig).map(({id,namen,phase,spiel,gruppenname,logo,live})=>({id,namen,phase,spiel,gruppenname,logo,live}));
      return antwort({gruppen});
    }
    const id=await adresse(d.key);
    const eigene=gestartet.get(ip)||new Set();
    if(!eigene.has(id) && eigene.size>=5)return antwort({},429);
    eigene.add(id);
    gestartet.set(ip,eigene);
    // Der lokale Cache zeigt Beitritte sofort. KV verbindet verschiedene Standorte.
    const aktualisieren=async()=>{
      const nah=await lies("nah")||{};
      for(const k in nah)if(nah[k].bis<=jetzt)delete nah[k];
      const alt=nah[id],ende=d.art==="ende";
      if(ende && alt && !alt.namen.length)return;
      const g={id,live:d.live===true||undefined,gruppenname:d.gruppenname,logo:d.logo,spiel:d.spiel,bis:jetzt+frist,namen:ende?[]:d.namen,phase:ende?"":d.phase};
      const vergleich=JSON.stringify([g.namen,g.phase,g.spiel,g.gruppenname,g.logo,g.live]);
      const neu=!alt || ende || jetzt-alt.fern>=100000 ||
        (jetzt-alt.fern>=4000 && vergleich!==alt.stand);
      let gespeichert=false;
      if(neu){
        // Auch eine Abmeldung überschreibt ältere Listen an anderen Standorten.
        if(alt && jetzt-alt.fern<1100)await new Promise(r=>setTimeout(r,1100-(jetzt-alt.fern)));
        try{
          await kv.put(prefix+id,"1",{expirationTtl:180,metadata:g});
          gespeichert=true;
        }catch(e){
          // Bei einer KV-Störung bleibt die Liste am eigenen Standort verfügbar.
          if(!cache)throw e;
        }
      }
      nah[id]={...g,fern:gespeichert?jetzt:(alt?.fern||0),stand:gespeichert?vergleich:alt?.stand};
      await merke("nah",nah,190);
    };
    schreiben=schreiben.catch(()=>{}).then(aktualisieren);
    await schreiben;
    return antwort({id});
  }catch{return antwort({},503)}
}
