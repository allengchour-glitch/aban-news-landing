// Kurze, lokal erzeugte Klänge. Kein Download und kein Zugriff auf das Mikrofon.
export function tonstudio() {
  let ctx, master, pegel, rauschen, takt = 0, schritt = 0, vorher, sekunde, phase;
  const wecken = () => {
    try {
      if (!ctx) {
        ctx = new AudioContext();
        master = ctx.createGain();
        master.connect(ctx.createDynamicsCompressor()).connect(ctx.destination);
        rauschen = ctx.createBuffer(1, ctx.sampleRate * 0.45, ctx.sampleRate);
        const kanal = rauschen.getChannelData(0);
        for (let i=0;i<kanal.length;i++) kanal[i]=Math.random()*2-1;
      }
      if (ctx.state === "suspended") ctx.resume().catch(()=>{});
    } catch {}
  };
  document.addEventListener("pointerdown",wecken);
  document.addEventListener("keydown",wecken);
  function laut(wert) {
    if (!master || wert === pegel) return;
    pegel = wert;
    master.gain.setTargetAtTime(wert,ctx.currentTime,0.015);
  }
  function stimme(art, start, ende, dauer, pegel, zeit=0, ort=0) {
    if (!master || document.hidden || ctx.state !== "running") return;
    const t=ctx.currentTime+zeit, v=ctx.createGain(), luft=art==="luft";
    const o=luft ? ctx.createBufferSource() : ctx.createOscillator();
    let filter;
    if (luft) {
      o.buffer=rauschen;
      filter=ctx.createBiquadFilter();
      filter.type="bandpass";
      filter.Q.value=1.4;
      o.connect(filter).connect(v);
    } else { o.type=art; o.connect(v); }
    const frequenz=(filter || o).frequency;
    frequenz.setValueAtTime(start,t);
    frequenz.exponentialRampToValueAtTime(ende,t+dauer);
    v.gain.setValueAtTime(0.0001,t);
    v.gain.exponentialRampToValueAtTime(pegel,t+Math.min(0.024,dauer*0.17));
    v.gain.exponentialRampToValueAtTime(0.0001,t+dauer);
    if (ort && ctx.createStereoPanner) {
      const pan=ctx.createStereoPanner();
      pan.pan.value=ort;
      v.connect(pan).connect(master);
    } else v.connect(master);
    o.start(t); o.stop(t+dauer+0.015);
  }
  const noten={
    gold:[988,1480],serie:[784,1047,1319,1568,2093],mut:[659,988,1319],
    kopie:[440,554,220,110],sprint:[180,380,720],reingelegt:[440,349,277,110,100],
    ereignis:[523,784,1046],pfiff:[900,1300,1000],treffer:[420,610,880],
    fang:[164,92],scan:[370,370,740],tanz:[392,494,587,784],geist:[700,430,340],
    tunnel:[190,400,800],tausch:[988,494,247,988],spur:[330,660,990],wechsel:[470,640],
    sieg:[523,659,784,1046,1318,1568],ende:[392,330,262],jagd:[196,392,587],
    gefangen:[392,196,98],verstecken:[660,880],
  };
  function spiele(a,e,p) {
    const pan=e && p ? Math.tanh((e.x-p.x)/3)*0.9 : 0;
    const v=e && p ? 1/(1+Math.hypot(e.x-p.x,e.z-p.z)*0.1):1;
    if (a==="quak" || a==="reingelegt" || a==="sahne") {
      for (const t of [0,.16]) {
        stimme("sawtooth",376,179,.129,.047*v,t,pan);
        stimme("triangle",745,411,.114,.082*v,t,pan);
        stimme("luft",1540,820,.108,.14*v,t,pan);
      }
    }
    if (a==="rutsch") {
      stimme("sine",460,1510,.16,.118*v,0,pan);
      stimme("sine",1490,109,.53,.13*v,.148,pan);
      stimme("triangle",204,48,.22,.16*v,.62,pan);
    }
    if (a==="wurf") stimme("luft",521,3600,.32,.32*v,0,pan);
    if (a==="sahne" || a==="platsch") {
      stimme("luft",2100,260,.29,.57*v,0,pan);
      for (let i=0;i<5;i++) stimme("sine",240+i*96,90,.099,.114*v,i*.047,pan);
    }
    const l=noten[a];
    if (!l) return;
    if (["sprint","fang","tausch","geist","tunnel","wechsel","spur"].includes(a))
      stimme("luft",240,3200,0.34,0.28*v,0,pan);
    if (["treffer","gefangen","reingelegt","jagd","serie"].includes(a))
      stimme("sine",210,45,0.32,0.29*v,0,pan);
    l.forEach((n,i)=>{
      const zeit=i*(a==="gold"?0.064:0.097);
      const gliss=a==="pfiff"?1.25:a==="tausch"?0.53:a==="scan"?1.6:1;
      stimme(a==="pfiff"?"sine":"triangle",n,n*gliss,0.25,0.105*v,zeit,pan);
      if (["serie","gold","sieg","pfiff"].includes(a))
        stimme("sine",n*2,n*2*gliss,0.38,0.034*v,zeit+0.025,pan);
    });
  }
  function umgebung(s,p,gefahr) {
    if (!ctx || document.hidden) return;
    const t=ctx.currentTime, sek=Math.ceil(s.zeit);
    if (phase!==s.phase) { phase=s.phase; sekunde=null; vorher=null; }
    if (sek!==sekunde && sek>0 && sek<=(s.phase==="jagd"?10:3))
      stimme("sine",sek<=3?1050:720,540,0.14,0.095);
    sekunde=sek;
    if (p.aus) return;
    if (gefahr && t>takt) {
      takt=t+0.95-gefahr*0.51;
      stimme("sine",142,60,0.17,0.21*gefahr);
      stimme("sine",115,54,0.14,0.16*gefahr,0.14);
    }
    if (vorher && t>schritt && Math.hypot(p.x-vorher.x,p.z-vorher.z)>0.04) {
      schritt=t+(p.boost?0.135:0.235);
      stimme("luft",s.welt===7?3800:960,210,0.12,0.14);
      stimme("sine",140,69,0.084,0.075);
    }
    vorher={x:p.x,z:p.z};
  }
  return {laut,spiele,umgebung};
}
