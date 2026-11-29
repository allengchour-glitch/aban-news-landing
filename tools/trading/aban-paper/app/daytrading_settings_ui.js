// Nur die vom Dienst bestätigte Konfiguration anzeigen/exportieren; keine Einstellungs- oder Handelsanfrage.
const el=id=>document.getElementById(id);
const number=x=>x.toLocaleString('de-DE',{maximumFractionDigits:4});
export function settingsSummary(s) {
  if(s?.format!=='aban-paper-settings')return 'Ausführungsregeln sind noch nicht durch den Dienst bestätigt.';
  const stop=s.exits.kind==='atr'?'ATR-Stop '+number(s.exits.minStopPct)+'–'+number(s.exits.maxStopPct)+' %':'Stop '+number(s.exits.stopPct)+' %';
  const target=s.exits.kind==='atr'?'Ziel '+number(s.exits.targetMultiple)+' × Stop-Abstand':'Ziel '+number(s.exits.targetPct)+' %';
  return number(s.amount)+' Papier-USDT je Trade · '+stop+' · '+target+' · Zeitlimit '+s.exits.maxMinutes+' Minuten. Einsatzbudget für höchstens '+s.limits.maxPositionsByAmount+' Positionen, vor weiterer Risikoprüfung. Gebührenannahme '+number(s.costs.feePerSide*100)+' % je Richtung plus beobachteter Spread. Kein bestätigter Gewinnvorteil.';
}
let confirmed=null;
el('settings-export').addEventListener('click',()=>{
  if(!confirmed)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify({...confirmed,exportedAt:Date.now()},null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='papier-konfiguration.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
export function updateSettings(data) {
  const s=data?.settings,hash=data?.settingsHash;
  if(!data?.available||s?.format!=='aban-paper-settings'||!(/^[a-f0-9]{64}$/).test(hash||'')) {
    confirmed=null;el('settings-export').disabled=true;
    el('settings-status').textContent='Aktive Konfiguration nicht bestätigt. Angezeigte frühere Werte sind kein aktueller Betriebsnachweis.';
    return;
  }
  if(confirmed?.settingsHash===hash){el('settings-export').disabled=false;return;}
  confirmed={settings:s,settingsHash:hash,paperOnly:true};el('settings-export').disabled=false;
  el('settings-status').textContent='Parameter-Fingerabdruck: '+hash+' · keine Gewinnzertifizierung';
  const stop=s.exits.kind==='atr'?number(s.exits.atrMultiplier)+' × ATR, '+number(s.exits.minStopPct)+'–'+number(s.exits.maxStopPct)+' %':number(s.exits.stopPct)+' %';
  const target=s.exits.kind==='atr'?number(s.exits.targetMultiple)+' × Stop-Abstand':number(s.exits.targetPct)+' %';
  const rows=[['Märkte',s.markets.join(', ')],['Dienstprofil',s.profile],['Betriebsart','Papierhandel · öffentliche Binance-Spotdaten'],['Einsatz je Trade',number(s.amount)+' Papier-USDT'],
    ['Stop / Ziel',stop+' / '+target],['Zeitlimit',number(s.exits.maxMinutes)+' Minuten, nächster frischer Kurs'],
    ['Positionen / Einsatzkapazität',s.limits.maxPositions+' eingestellt / höchstens '+s.limits.maxPositionsByAmount+' nach Einsatzbudget'],
    ['Gesamteinsatz / Stoprisiko-Modell',number(s.limits.maxAmount)+' / '+number(s.limits.maxStopRisk)+' Papier-USDT'],
    ['Einzelrisikogrenze',number(s.risk.perEntryAccountFraction*100)+' % je unabhängigem Konto'],
    ['Tagesverlustbudget',number(s.risk.dailyRealizedLossFraction*100)+' % realisierte Verluste je Konto'],
    ['Verlustpause',s.risk.lossesBeforePause+' Verluste → '+number(s.risk.cooldownMs/60000)+' Minuten'],
    ['Gebührenmodell',number(s.costs.feePerSide*100)+' % je Richtung · Kontotarif unbestätigt'],
    ['Slippage-Modell',number(s.costs.bookedExtraSlippage*100)+' % gebucht / '+number(s.costs.stressSlippagePerSide*100)+' % zusätzlicher Stress je Richtung'],
    ['Auswahl bei knappen Plätzen',s.execution.entryPriority==='fewest-closed-trades-per-market-v1'?'Je Markt: weniger abgeschlossene Trades zuerst; bei Gleichstand feste Regelreihenfolge':'Für diesen Datenstand nicht bestätigt'],
    ['Daueranalyse',s.continuousAnalysis?'AN, auch bei Handelspause':'Nur bei aktivem Betrieb']];
  if (s.execution.sharedPaperWalletInitial===1000) rows.splice(4,0,['Gemeinsames Startkapital','1.000 Papier-USDT für Strategiepositionen']);
  if (Number.isFinite(s.risk.sharedDailyLossFraction)) rows.push(['Gemeinsames Tagesrisikobudget',
    number(s.risk.sharedDailyLossFraction*100)+' % des Startkapitals · realisierte Verluste und modelliertes Risiko · UTC-Tag']);
  if (s.execution.entryBookLiquidity==='best-price-shared-per-side-v1') rows.push(['Orderbuchprüfung bei Einstiegen','Jede Buchseite teilt ihre sichtbare Bestpreismenge unter neuen Strategieeinstiegen.']);
  el('settings-values').replaceChildren(...rows.map(([label,value])=>{const div=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;div.append(dt,dd);return div;}));
  el('settings-assumptions').textContent=s.independentAccounts+' getrennte Papierkonten. Stoprisiko ist ein Modell, keine Verlustgarantie bei Kurslücken. Gebühren, Börsenregeln, Orderbuchtiefe, Teilfüllungen und Funding/Leihe sind nicht vollständig verifiziert oder modelliert. Keine privaten Börsenaufträge und kein unabhängiger Gewinnnachweis.';
}
