import test from "node:test";
import assert from "node:assert/strict";
import {suchen} from "../../js/arcade-suche.mjs";

function umgebung(t,gruppen){
  const ziele=[],speicher=new Map(),dialog=new EventTarget();
  dialog.open=true;
  const taste={textContent:"Öffentlich spielen",disabled:false,closest:()=>dialog};
  for(const [name,wert] of Object.entries({
    location:{assign:ziel=>ziele.push(ziel)},
    sessionStorage:{setItem:(k,v)=>speicher.set(k,v)},
    fetch:async()=>({ok:true,json:async()=>({gruppen})})
  })){
    const alt=Object.getOwnPropertyDescriptor(globalThis,name);
    Object.defineProperty(globalThis,name,{value:wert,writable:true,configurable:true});
    t.after(()=>{if(alt)Object.defineProperty(globalThis,name,alt);else delete globalThis[name]});
  }
  return {taste,ziele,speicher,dialog};
}
test("Direkt zu einem wartenden Partner im gewählten Spiel",async t=>{
  const id="a".repeat(32);
  const {taste,ziele,speicher}=umgebung(t,[
    {id:"b".repeat(32),spiel:"pong",phase:"wartet",namen:["Tom"]},
    {id,spiel:"memory",phase:"wartet",namen:["Mia"]}
  ]);
  await suchen("memory",taste);
  assert.deepEqual(ziele,["/versteck#offen-"+id]);
  assert.equal(speicher.get("versteckBeitritt"),id);
});
test("Doppeltippen öffnet nur eine Gruppe",async t=>{
  const {taste,ziele,speicher}=umgebung(t,[]);
  await Promise.all([suchen("park",taste),suchen("park",taste)]);
  assert.deepEqual(ziele,["/versteck#gruppe=park"]);
  assert.equal(speicher.get("arcadeGruppenstart"),"park");
});
test("Wer das Menü schließt, bleibt im Spiel",async t=>{
  const {taste,ziele,dialog}=umgebung(t,[]);
  const suche=suchen("wort",taste);
  dialog.open=false;dialog.dispatchEvent(new Event("close"));
  await suche;
  assert.deepEqual(ziele,[]);
  assert.equal(taste.disabled,false);
  assert.equal(taste.textContent,"Öffentlich spielen");
});
test("Bei Netzfehler bleibt die Spielauswahl vorausgefüllt",async t=>{
  const {taste,ziele}=umgebung(t,[]);
  globalThis.fetch=async()=>({ok:false});
  await suchen("dungeon",taste);
  assert.deepEqual(ziele,["/spiele?suche=dungeon"]);
});
