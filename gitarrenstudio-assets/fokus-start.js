// Alte Direktlinks bleiben beim jeweiligen Kurs. Die PWA empfängt geteilte Links per GET.
(()=>{
  // Nur der Kurzcode reist im URL-Fragment. Sofort aus dem Verlauf nehmen.
  const einladung=/^#dg=([A-Z2-9]{16})$/.exec(location.hash);
  if(einladung){
    history.replaceState(null,'',location.pathname+'?daniel=geraete');
    window.danielEinladung=einladung[1];
  }
  const q=new URLSearchParams(location.search);
  const geteilt=q.has('geteilt')||q.has('songurl')||q.has('titel');
  const normal=(!location.hash||location.hash==='#daniel')&&[...q.keys()].every(k=>
    /^(utm_|gclid|fbclid|daniel$)/.test(k)||k==='lied'&&q.get('daniel')==='konzert');
  if(geteilt||normal)document.documentElement.classList.add('fokusAn');
  window.addEventListener('load',()=>{
    if(!window.FokusUnterricht)document.documentElement.classList.remove('fokusAn');
  });
})();
