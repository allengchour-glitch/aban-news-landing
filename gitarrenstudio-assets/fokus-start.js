// Alte Direktlinks bleiben beim jeweiligen Kurs. Die PWA empfängt geteilte Links per GET.
(()=>{
  const q=new URLSearchParams(location.search);
  const geteilt=q.has('geteilt')||q.has('songurl')||q.has('titel');
  const normal=(!location.hash||location.hash==='#daniel')&&[...q.keys()].every(k=>/^(utm_|gclid|fbclid|daniel$)/.test(k));
  if(geteilt||normal)document.documentElement.classList.add('fokusAn');
  window.addEventListener('load',()=>{
    if(!window.FokusUnterricht)document.documentElement.classList.remove('fokusAn');
  });
})();
