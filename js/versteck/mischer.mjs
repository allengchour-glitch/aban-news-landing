// Pegel bleiben auf diesem Gerät. Die Audio-Elemente übernehmen die Wiedergabe.
export function mischer(){
  let ctx;
  const quellen=new Map(),werte=new Map(),kurve=new Uint8Array(512);
  function an(){
    try{
      ctx??=new AudioContext();
      ctx.resume().catch(()=>{});
    }catch{}
  }
  function dazu(id,stream,a){
    weg(id);
    const q={a,bis:0};
    quellen.set(id,q);
    if(a)laut(id,werte.get(id)??1);
    if(!ctx)return;
    try{
      q.meter=ctx.createAnalyser();
      q.meter.fftSize=kurve.length;
      q.src=ctx.createMediaStreamSource(stream);
      q.src.connect(q.meter);
    }catch{}
  }
  function weg(id){
    const q=quellen.get(id);
    q?.src?.disconnect();
    quellen.delete(id);
  }
  function laut(id,v){
    werte.set(id,v);
    const a=quellen.get(id)?.a;
    if(a){a.muted=v===0;a.volume=v}
  }
  function redet(id){
    const q=quellen.get(id);
    if(!q?.meter||q.a?.muted)return false;
    q.meter.getByteTimeDomainData(kurve);
    let sum=0;
    for(const v of kurve)sum+=(v-128)**2;
    if(sum>kurve.length*12)q.bis=performance.now()+340;
    return q.bis>performance.now();
  }
  return {an,dazu,weg,laut,redet,wert:id=>werte.get(id)??1,ende:()=>ctx?.close()};
}
