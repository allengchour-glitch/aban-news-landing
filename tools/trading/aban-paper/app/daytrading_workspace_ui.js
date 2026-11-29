// Navigation öffnet die Einrichtung, ohne Kontodaten abzurufen oder Einstellungen zu ändern.
function revealBroker(){
  if(['#broker-workspace','#binance-live','#plus500-setup'].includes(location.hash)){
    document.getElementById('broker-workspace').open=true;
    document.querySelector(location.hash)?.scrollIntoView({block:'start'});
  }
}
addEventListener('hashchange',revealBroker);
revealBroker();
