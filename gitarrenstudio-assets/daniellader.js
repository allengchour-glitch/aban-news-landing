/* Lädt Daniels Aufnahmen für die Reiter Gitarre und Percussion erst, wenn eine Lektion sie braucht.
   Je Paket sechs Lektionen. Bis das Paket da ist, spricht die bisherige Stimme. */
window.DanielLader=(()=>{
  'use strict';
  const V='1',geladen=new Map();
  const paket=({nr,perc,reise,pro,slug})=>reise||pro||slug||!(nr>=0)?null:perc?(nr<26?'p'+(Math.floor(nr/6)+1):null):
    nr<40?'g'+(Math.floor(nr/6)+1):null;
  function wahl(info){
    if(!info.reise)holen({name:'z',fertig:info.fertig});
    return holen({...info,name:paket(info)});
  }
  function holen(info){
    const name=info.name;
    if(!name)return Promise.resolve(false);
    if(geladen.has(name))return geladen.get(name);
    const task=new Promise(resolve=>{
      const script=document.createElement('script');
      script.src='gitarrenstudio-assets/daniel-'+name+'.js?v='+V;
      script.onload=()=>{script.remove();window.Sound?.clearVoices();window.Unterricht?.refresh?.();info.fertig?.();resolve(true);};
      script.onerror=()=>{script.remove();geladen.delete(name);resolve(false);};
      document.head.append(script);
    });
    geladen.set(name,task);
    return task;
  }
  return Object.freeze({wahl,paket});
})();
