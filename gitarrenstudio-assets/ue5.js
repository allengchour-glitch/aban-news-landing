/* Lehrer-Clips aus Unreal Engine 5 (docs/GITARRE-UE5-ANLEITUNG.md).
   Liegt gitarrenstudio-assets/ue5/ue5.json vor, zeigt das Foto-Feld den passenden Clip:
   ruhe (Vorgabe), spricht (Erklärung, Tipp, Unterricht), spielt (Groove, Test, Song), lob (Rückmeldung).
   Ohne Manifest bleibt alles wie bisher. Die 3D-Ansicht hat Vorrang. */
window.UE5Lehrer=(()=>{
  'use strict';
  const zustand=a=>/^(talk|tip|teach)$/.test(a)?'spricht':/^(beat|check|song)$/.test(a)?'spielt':a==='feedback'?'lob':'ruhe';
  let clips=null,video=null,jetzt='';
  function wechseln(){
    if(!video)return;
    const z=zustand(document.body.dataset.lehrer||'');
    // Ohne passenden Clip (und ohne Ruhe-Clip) bleibt Daniels Foto sichtbar.
    const photo=document.getElementById('photo');
    const sichtbar=!photo.classList.contains('hand')&&!document.hidden;
    const name=sichtbar?(clips[z]||clips.ruhe||''):'';
    photo.classList.toggle('ue5',!!name);
    if(!name){video.pause();jetzt='';return}
    if(name===jetzt)return;
    jetzt=name;video.src='gitarrenstudio-assets/ue5/'+name;
    video.loop=z!=='lob';
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches)video.play().catch(()=>{});
  }
  async function start(){
    const photo=document.getElementById('photo');
    // Die interaktive Bühne hat ihre eigene Uhr und braucht keinen Hintergrundfilm.
    if(!photo||photo.classList.contains('hand')||!photo.querySelector('img'))return;
    try{
      const r=await fetch('gitarrenstudio-assets/ue5/ue5.json',{cache:'no-cache'});
      if(!r.ok)return;
      const m=await r.json();
      if(!m||typeof m.clips!=='object')return;
      clips=Object.fromEntries(Object.entries(m.clips).filter(([k,v])=>/^(ruhe|spricht|spielt|lob)$/.test(k)&&/^ue5-[a-z]+\.mp4$/.test(v)));
      if(!Object.keys(clips).length)return;
    }catch(_){return}
    video=document.createElement('video');
    video.className='ue5Video';video.muted=true;video.playsInline=true;video.setAttribute('aria-hidden','true');
    video.addEventListener('ended',()=>{if(!video.loop){jetzt='';document.body.dataset.lehrer==='feedback'||wechseln()}});
    const ziel=photo.querySelector('img');
    if(!ziel||photo.classList.contains('hand'))return;
    ziel.after(video);
    document.addEventListener('visibilitychange',wechseln);
    new MutationObserver(wechseln).observe(photo,{attributes:true,attributeFilter:['class']});
    new MutationObserver(wechseln).observe(document.body,{attributes:true,attributeFilter:['data-lehrer']});
    wechseln();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
  return Object.freeze({zustand});
})();
