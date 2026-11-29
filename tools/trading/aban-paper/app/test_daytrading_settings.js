import {test} from 'node:test';
import assert from 'node:assert/strict';
import {executionSettings} from './daytrading_settings.js';
import {POLICY,FEE} from './daytrading_kern.js';
import {PARALLEL,RULES,ENTRY_PRIORITY} from './daytrading_forward.js';
test('Bestätigte Einstellungen kommen aus tatsächlichen Ausführungs- und Risikokonstanten',()=>{
 const s=executionSettings();assert.equal(s.amount,RULES.amount);assert.equal(s.exits.maxMinutes,RULES.maxMinutes);
 assert.equal(s.risk.perEntryAccountFraction,POLICY.tradeRisk);assert.equal(s.risk.dailyRealizedLossFraction,POLICY.dailyLoss);
 assert.equal(s.costs.feePerSide,FEE);assert.equal(s.limits.maxStopRisk,PARALLEL.maxStopRisk);
 assert.equal(s.execution.entryPriority,ENTRY_PRIORITY);assert.equal(s.execution.privateOrders,false);assert.equal(s.evidence.profitabilityConfirmed,false);
});
test('Vier Profile zeigen korrekte Einsatz- und Zeitgrenzen, kein geheimes Profi-Preset',()=>{
 for(const[profile,amount,minutes,capacity]of[['standard',100,15,8],['scalping-v1',100,5,8],['scalping-aggressiv-v1',100,3,8],['scalping-risiko-v1',300,3,2]]){
 const s=executionSettings(profile,8,true);assert.equal(s.amount,amount);assert.equal(s.exits.maxMinutes,minutes);
 assert.equal(s.limits.maxPositionsByAmount,capacity);assert.equal(s.continuousAnalysis,true);
 assert.equal(s.costs.actualAccountFeeVerified,false);assert.equal(s.execution.venueFiltersVerified,false);
 }
 assert.equal(executionSettings('scalping-risiko-v1',1).limits.maxPositionsByAmount,1);
});
test('Ungültige Grenzen/Profile abweisen und keine veränderlichen Policy-Referenzen zurückgeben',()=>{
 for(const n of [0,9,1.5,NaN])assert.throws(()=>executionSettings('standard',n));
 assert.throws(()=>executionSettings('unlimited'));assert.throws(()=>executionSettings('standard',8,'true'));
 const s=executionSettings('scalping-v1');s.filters.amount=999;s.risk.perEntryAccountFraction=1;
 assert.equal(executionSettings('scalping-v1').amount,100);assert.equal(POLICY.tradeRisk,.005);
});
