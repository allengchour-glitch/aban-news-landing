// Geräusche 0–28 aus Kenney Impact Sounds und Interface Sounds (CC0).
// https://kenney.nl/assets/impact-sounds · https://kenney.nl/assets/interface-sounds
// Danach Wind, Pfiff und Ente. Jede Spur belegt 600 ms, inklusive Ausklang.
const klang = {
  treffer:15, gefangen:16, gold:17, wechsel:18, kopie:19, serie:20, sieg:21,
  jagd:22, fang:23, platsch:24, rutsch:25, scan:26, spur:26, verstecken:28,
  ereignis:22, ende:18, tanz:19, mut:17, sprint:29, geist:29, tunnel:29,
  lift:17, keller:17, tausch:29, wurf:29, pfiff:30, signal:30, quak:31, reingelegt:31, sahne:24,
};
export function tonstudio() {
  let ctx, master, bank, laden, pegel = 0, takt = 0, vorher, sekunde, phase, seite = 0, winkel = 0;
  let strecke = 0, zuletzt = -1;
  const ab = new Map();
  function wecken() {
    try {
      if (!ctx) {
        ctx = new AudioContext();
        master = ctx.createGain();
        master.gain.value = pegel;
        const schutz = ctx.createDynamicsCompressor();
        schutz.threshold.value = -13;
        schutz.ratio.value = 5;
        master.connect(schutz).connect(ctx.destination);
      }
      if (ctx.state === "suspended") ctx.resume().catch(()=>{});
      if (!laden) laden = fetch(new URL("./geraeusche.mp3?v=5", import.meta.url))
        .then(r => r.arrayBuffer()).then(d => ctx.decodeAudioData(d))
        .then(d => { bank = d; }).catch(()=>{ laden = null; });
    } catch {}
  }
  document.addEventListener("pointerdown",wecken);
  document.addEventListener("keydown",wecken);
  function laut(wert, blick = winkel) {
    winkel = blick;
    if (wert === pegel) return;
    pegel = wert;
    if (master) master.gain.setTargetAtTime(wert,ctx.currentTime,.018);
  }
  function ton(n, v, tempo = 1, ort = 0, verzug = 0) {
    if (!bank || !pegel || document.hidden || ctx.state !== "running") return;
    const quelle = ctx.createBufferSource(), gain = ctx.createGain();
    quelle.buffer = bank;
    quelle.playbackRate.value = tempo * (.965 + Math.random()*.07);
    gain.gain.value = v;
    quelle.connect(gain);
    if (ort && ctx.createStereoPanner) {
      const pan = ctx.createStereoPanner();
      pan.pan.value = ort;
      gain.connect(pan).connect(master);
    } else gain.connect(master);
    quelle.start(ctx.currentTime + verzug, n*.6, .59);
  }
  function spiele(a,e,p) {
    const n = klang[a];
    if(a==="tuer" && p && e){
      const x=e.x-p.x,z=e.z-p.z;
      const pan=Math.tanh((x*Math.cos(winkel)-z*Math.sin(winkel))/2);
      ton(29,.095,1.13,pan);
      ton(12,.08,.87,pan,.16);
      return;
    }
    if (!bank || n === undefined || ctx.currentTime < (ab.get(a) || 0)) return;
    ab.set(a,ctx.currentTime + (n===31 ? .36 : .085));
    const x = e && p ? e.x-p.x : 0, z = e && p ? e.z-p.z : 0;
    const ort = Math.tanh((x*Math.cos(winkel)-z*Math.sin(winkel))/3)*.88;
    const v = (n===30 ? .23 : n===31 ? .21 : .42)/(1+Math.hypot(x,z)*.14);
    ton(n,v,n===17 ? 1.35 : n===29 ? 1.4 : 1,ort);
    if (a==="sahne" || a==="rutsch") ton(16,v*.8,.95,ort,.09);
    if (a==="treffer" || a==="sieg") ton(17,v*.65,1.2,ort,.12);
  }
  const schritte=new Map();
  function umgebung(s,p,gefahr,feld) {
    if (!bank || document.hidden) return;
    const t=ctx.currentTime, sek=Math.ceil(s.zeit);
    if (phase!==s.phase) { phase=s.phase; sekunde=null; schritte.clear(); vorher=null; strecke=0; }
    if (sek!==sekunde && sek>0 && sek<=3) ton(27,.21,.87);
    sekunde=sek;
    if (p.aus) return;
    if (gefahr && t>takt) {
      takt=t+1.05-gefahr*.49;
      ton(16,.26*gefahr,.53);
      ton(16,.17*gefahr,.56,0,.15);
    }
    const boden = [5,9,12].includes(s.welt) ? 3 : s.welt===7 ? 6 :
      [6,11].includes(s.welt) ? 9 : s.welt===4 ? [12,9,6][p.og] : 0;
    // Schritte werden aus den tatsächlich gelaufenen Strecken berechnet.
    // Kopien klingen wie echte Spieler, Teleports bleiben still.
    const aktiv=new Set();
    for(const o of [...s.spieler,...(s.kopien||[])]){
      if(!o.dabei||o.aus||o.schutz||o.og!==p.og||(o!==p && s.phase!=="jagd"))continue;
      const x=o.x-p.x,z=o.z-p.z,d=Math.hypot(x,z);
      if(d>6)continue;
      aktiv.add(o.id);
      const alt=schritte.get(o.id);
      const weg=alt?Math.hypot(o.x-alt.x,o.z-alt.z):0;
      const sp={x:o.x,z:o.z,flug:!!o.flug,weg:(alt?.weg||0)+weg};
      schritte.set(o.id,sp);
      if(o.flug||weg>1.6){sp.weg=0;continue;}
      if(!alt?.flug && (o===p||sp.weg<.79))continue;
      sp.weg=0;
      const pan=Math.tanh((x*Math.cos(winkel)-z*Math.sin(winkel))/2.2)*.9;
      const v=(alt?.flug ? .25:.145)*(1-d/6)*(o===p||feld.blick(p,o)?1:.32);
      ton(boden+Math.floor(Math.random()*3),v,alt?.flug ? .79:.97,pan);
      if(alt?.flug)ton(16,v*.43,.8,pan,.047);
    }
    for(const id of schritte.keys())if(!aktiv.has(id))schritte.delete(id);
    const weg = vorher ? Math.hypot(p.x-vorher.x,p.z-vorher.z) : 0;
    vorher={x:p.x,z:p.z};
    if(p.flug){strecke=0;return;}
    if (weg>1.7 || weg<.002) return;
    strecke+=weg;
    if (strecke<.72) return;
    strecke%=.72;
    zuletzt=(zuletzt+1+Math.floor(Math.random()*2))%3;
    seite=1-seite;
    ton(boden+zuletzt,p.boost ? .22 : .14,seite ? 1.04 : .96,seite ? .12 : -.12);
  }
  return {laut,spiele,umgebung};
}
