// Nur auf diesem Gerät. Der Einladungscode bleibt außerhalb des öffentlichen Verzeichnisses.
window.ArcadeGruppen=(()=>{
  function key(){
    try{return 'arcadeKreise1.'+(JSON.parse(localStorage.getItem('abanProfile'))?.aktiv||'gast')}
    catch{return 'arcadeKreise1.gast'}
  }
  function liste(){
    try{
      const daten=JSON.parse(localStorage.getItem(key()));
      return daten.filter(g=>g&&typeof g.name==='string'&&typeof g.host==='boolean'&&/^[a-f0-9]{32}$/.test(g.code));
    }catch{return []}
  }
  function merken(code,host,name,logo){
    if(!/^[a-f0-9]{32}$/.test(code))return false;
    const rest=liste().filter(g=>g.code!==code);
    try{
      localStorage.setItem(key(),JSON.stringify([{code,host,name:(name||'Freundesgruppe').slice(0,22),logo:logo||0},...rest]));
      return true;
    }catch{return false}
  }
  function vergessen(code){
    try{localStorage.setItem(key(),JSON.stringify(liste().filter(g=>g.code!==code)));return true}
    catch{return false}
  }
  function oeffnen(g){
    if(!liste().some(t=>t.code===g.code))return false;
    try{sessionStorage.setItem(key()+'.ziel',g.code)}catch{return false}
    location.assign('/versteck#meine-gruppe');
    return true;
  }
  function ziel(){
    try{
      const k=key()+'.ziel',id=sessionStorage.getItem(k);
      sessionStorage.removeItem(k);
      return liste().find(g=>g.code===id);
    }catch{}
  }
  return {liste,merken,vergessen,oeffnen,ziel};
})();
