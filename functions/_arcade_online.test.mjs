// node functions/_arcade_online.test.mjs  (ohne Netz, ohne Abhängigkeiten)
import assert from "node:assert/strict";
import { onRequest } from "./api/arcade-online.js";

class KV { // wie Cloudflare KV, wahlweise mit blindem Fleck für einen anderen Standort
  constructor() { this.m = new Map(); this.blind = false; }
  async put(k, v, o = {}) { this.m.set(k, { v, metadata: o.metadata, ttl: o.expirationTtl }); }
  async get(k, art) { const e = this.blind ? null : this.m.get(k); return e ? art === "json" ? JSON.parse(e.v) : e.v : null; }
  async getWithMetadata(k) { return {metadata:this.blind ? null : this.m.get(k)?.metadata}; }
  async delete(k) { this.m.delete(k); }
  async list({ prefix }) { return { list_complete: true, keys: this.blind ? [] : [...this.m].filter(([k]) => k.startsWith(prefix)).map(([name, e]) => ({ name, metadata: e.metadata })) }; }
}
class Lager { constructor() { this.m = new Map(); } async match(r) { return this.m.get(r.url)?.clone(); } async put(r, a) { this.m.set(r.url, a.clone()); } }
const kv = new KV(); let ip = "1.1.1.1", zeit = 1.8e12;
Date.now = () => zeit;
const setzeLager = (l) => Object.defineProperty(globalThis, "caches", { configurable: true, value: l ? { default: l } : undefined });
setzeLager(new Lager());
async function ruf(body, { env = { RIFT_KV: kv }, kopf = {}, methode = "POST" } = {}) {
  const r = await onRequest({ env, request: new Request("https://x.test/api/arcade-online", { method: methode, duplex: "half",
    headers: { "Origin": "https://x.test", "Content-Type": "application/json", "CF-Connecting-IP": ip, ...kopf }, body: methode === "POST" ? typeof body === "string" ? body : JSON.stringify(body) : undefined }) });
  return { s: r.status, ...(await r.json()) };
}
const T = (z) => z.repeat(64), A = T("a"), B = T("b"), C = T("c");
let n = 0; const ok = (b, t) => { n++; assert.ok(b, t); }, gleich = (a, b, t) => { n++; assert.deepEqual(a, b, t); };

// Zugang
gleich((await ruf({ action: "list" }, { methode: "GET" })).s, 405);
gleich((await ruf({ action: "list" }, { kopf: { Origin: "https://fremd.test" } })).s, 403);
gleich((await ruf({ action: "list" }, { env: {} })).s, 503);
gleich((await ruf("{" )).s, 400);
gleich((await ruf("x".repeat(600))).s, 413);
for (const f of [{ action: "constructor", token: A }, { action: "join", token: "kurz", name: "Mia" }, { action: "join", token: A, name: "<b>" }, { action: "join", token: A, name: " " }, { action: "holen" },
  { action: "join", token: A, name: "Mia", spiel: "../x" }]) gleich((await ruf(f)).s, 400, JSON.stringify(f));

// Anwesenheit
const a = await ruf({ action: "join", token: A, name: "Mia", bild: 7 }), b = await ruf({ action: "join", token: B, name: "Tom", bild: 99, spiel: "wacht" });
ok(/^[0-9a-f]{16}$/.test(a.id) && a.id !== b.id);
let l = (await ruf({ action: "list", token: A })).players;
gleich(l.map(p => [p.name, p.self, p.bild, p.spiel]), [["Mia", true, 7, ""], ["Tom", false, 0, "wacht"]]);
ok(!JSON.stringify(l).includes(A) && !JSON.stringify([...kv.m]).includes(A), "Der geheime Schlüssel bleibt geheim");
await ruf({ action: "join", token: C, name: "Eva" });
ok((await ruf({ action: "list" })).players.some(p => p.name === "Eva"), "Neue stehen sofort da, auch mit gemerkter Liste");

// Post
const p = { action: "post", token: A, name: "Mia", bild: 7, an: b.id };
gleich((await ruf({ ...p, art: "einladung", spiel: "wacht", raum: "ABCD" })).s, 200);
let post = (await ruf({ action: "holen", token: B })).post;
gleich([post.length, post[0].name, post[0].art, post[0].spiel, post[0].raum, post[0].von], [1, "Mia", "einladung", "wacht", "ABCD", a.id]);
gleich((await ruf({ action: "holen", token: C })).post, [], "Post geht nur an den Empfänger");
const gruppencode="ac".repeat(16);
gleich((await ruf({...p,art:"einladung",spiel:"gruppeversteck",raum:gruppencode})).s,200);
gleich((await ruf({action:"holen",token:B})).post[0].raum,gruppencode);
gleich((await ruf({...p,art:"einladung",spiel:"gruppejump",raum:"ABCD"})).s,400);
gleich((await ruf({...p,art:"einladung",spiel:"jump",raum:gruppencode})).s,400);
await ruf({ ...p, art: "einladung", spiel: "rift", raum: "ABCDEF" }); await ruf({ ...p, art: "gruss" });
post = (await ruf({ action: "holen", token: B })).post;
gleich(post.map(x => [x.art, x.raum]), [["einladung", "ABCDEF"], ["gruss", ""]], "Neue Einladung ersetzt die alte");
for (const f of [{ art: "text" }, { art: "einladung", spiel: "wacht" }, { art: "einladung", raum: "ABCD" }, { art: "gruss", raum: "<x>" }, { art: "gruss", an: "x" }, { art: "gruss", an: a.id }, { art: "gruss", name: "a\u200bb" }])
  gleich((await ruf({ ...p, ...f })).s, 400, JSON.stringify(f));
// Anderer Standort: der Zwischenspeicher fehlt, KV liefert
setzeLager(new Lager()); gleich((await ruf({ action: "holen", token: B })).post.length, 2);
gleich((await ruf({ action: "list" })).players.length, 3);
// Gleicher Standort: KV hinkt nach, der Zwischenspeicher liefert
kv.blind = true; await ruf({ ...p, art: "gleich" }); ok((await ruf({ action: "holen", token: B })).post.some(x => x.art === "gleich")); kv.blind = false;
// Ohne Zwischenspeicher geht es auch
setzeLager(null); gleich((await ruf({ action: "list" })).players.length, 3);
// Abmelden und ablaufen
setzeLager(new Lager()); await ruf({ action: "list" }); await ruf({ action: "leave", token: C });
ok(!(await ruf({ action: "list" })).players.some(x => x.name === "Eva"), "Abgemeldet ist sofort weg");
zeit += 181e3; gleich((await ruf({ action: "holen", token: B })).post, []);
zeit += 120e3; gleich((await ruf({ action: "list" })).players.length, 2, "Ein anderer Standort kennt nur KV: dort gilt die lange Frist");
zeit += 600e3; gleich((await ruf({ action: "list" })).players, []);
for (const [k, e] of kv.m) ok(e.ttl >= 60 && e.ttl <= 900, k);
// Gleicher Standort: 15 Minuten ab dem letzten Lebenszeichen
setzeLager(new Lager()); kv.m.clear(); await ruf({ action: "join", token: A, name: "Mia" });
zeit += 301e3; gleich((await ruf({ action: "list" })).players.length, 1, "Kurzer App-Wechsel");
zeit += 598e3; gleich((await ruf({ action: "list" })).players.length, 1);
zeit += 2e3; gleich((await ruf({ action: "list" })).players, []);
// Eine Stunde online, alle zwei Minuten ein Lebenszeichen: höchstens sieben Schreibvorgänge
let schreibt = 0; const put = kv.put; kv.put = function (...x) { schreibt++; return put.apply(this, x); };
for (let i = 0; i < 30; i++) { await ruf({ action: "join", token: C, name: "Eva", spiel: i % 2 ? "wacht" : "" }); zeit += 120e3; }
ok(schreibt <= 7 && schreibt >= 5, "Schreibvorgänge: " + schreibt);
gleich((await ruf({ action: "list" })).players.map(x => [x.name, x.spiel]), [["Eva", "wacht"]], "Das Spiel stimmt trotzdem sofort");
// Tagesgrenze erreicht: KV lehnt alles ab, am selben Standort geht es weiter
kv.put = kv.get = kv.list = kv.delete = async () => { throw new Error("limit"); }; setzeLager(new Lager());
const e1 = await ruf({ action: "join", token: A, name: "Mia" }); await ruf({ action: "join", token: B, name: "Tom" });
gleich((await ruf({ action: "list" })).players.length, 2);
gleich((await ruf({ ...p, art: "gruss" })).s, 200); gleich((await ruf({ action: "holen", token: B })).post.length, 1);
gleich((await ruf({ action: "leave", token: B })).s, 200); gleich((await ruf({ action: "list" })).players.map(x => x.id), [e1.id]);
for (const k of ["put", "get", "list", "delete"]) delete kv[k];
// Bremse
ip = "2.2.2.2"; zeit += 60e3; let s = 200, i = 0; while (s === 200 && i++ < 60) s = (await ruf({ ...p, art: "gruss" })).s; gleich([s, i], [429, 26]);
ip = "3.3.3.3"; gleich((await ruf({ action: "list" })).s, 200);
// Gleichzeitige Gesuche. Nur die Annahme für das gesuchte Spiel beendet die eigene Suche.
zeit += 60000;
setzeLager(new Lager());
const duo = await Promise.all([A,B].map((token,i)=>ruf({action:"join",token,name:i ? "Tom" : "Mia"})));
zeit += 2000;
const suche = {action:"suche", spiel:"tempel", art:"locker"};
for (const token of [A,B]) gleich((await ruf({...suche,token})).s,200);
const offen = async () => (await ruf({action:"list"})).players.filter(q => q.suche).map(q => q.id).sort();
const zusage = {action:"post", art:"ja", token:A, name:"Mia", an:duo[1].id};
zeit += 2000;
gleich((await ruf({...zusage,spiel:"jump"})).s,200);
gleich(await offen(),duo.map(q => q.id).sort());
gleich((await ruf({...zusage,spiel:"tempel"})).s,200);
gleich(await offen(),[duo[1].id]);
setzeLager(new Lager());
gleich(await offen(),[duo[1].id]);
zeit += 600000;
gleich(await offen(),[]);
// Privater Chat. Beide müssen zustimmen, ein dritter Token darf weder lesen noch schreiben.
zeit += 60000;
const paar = await Promise.all([A,B,C].map((token,i)=>ruf({action:"join",token,name:["Mia","Tom","Eva"][i]})));
const chat = async (i,j,art,kanal,text) => {
  zeit += 2000;
  return ruf({action:"post", token:[A,B,C][i], an:paar[j].id, art, kanal, text});
};
const frage = await chat(0,1,"chatfrage");
gleich(frage.s,200);
const kanal = frage.kanal;
gleich((await chat(0,1,"chat",kanal,"Hallo")).s,403);
gleich((await chat(2,0,"chatja",kanal)).s,409);
gleich((await chat(1,0,"chatja",kanal)).s,200);
gleich((await chat(0,1,"chat",kanal,"Hallo")).s,200);
gleich((await chat(0,1,"chat",kanal,"Zweite Nachricht")).s,200);
gleich((await chat(1,0,"chat",kanal,"Bereit")).s,200);
gleich((await chat(2,1,"chat",kanal,"Fremd")).s,403);
gleich((await chat(0,1,"chat",kanal,"a".repeat(97))).s,400);
gleich((await ruf({action:"holen",token:B})).post.filter(b=>b.art==="chat").map(b=>b.text),["Hallo","Zweite Nachricht"]);
gleich((await ruf({action:"holen",token:C})).post.filter(b=>b.text).length,0);
ok(!JSON.stringify(await ruf({action:"list"})).includes(kanal),"Kein Kanal im Verzeichnis");
gleich((await chat(0,1,"chatende",kanal)).s,200);
gleich((await chat(1,0,"chat",kanal,"Noch da?")).s,403);
gleich((await chat(1,0,"chatja",kanal)).s,403);
const frage2 = await chat(0,1,"chatfrage");
gleich((await chat(1,0,"chatnein",frage2.kanal)).s,200);
gleich((await chat(0,1,"chat",frage2.kanal,"Abgelehnt")).s,403);
zeit += 181000;
gleich((await ruf({action:"holen",token:B})).post.length,0);
// Der öffentliche Verlauf überlebt eine leere Lobby. Kein Import aus Privatdialogen.
ip="2.3.4.5";
gleich((await ruf({action:"platz"})).beitraege,[]);
const schreiben={action:"schreiben",token:A,text:"Wer spielt mit?",oeffentlich:true};
gleich((await ruf({...schreiben,token:undefined})).s,400);
gleich((await ruf({...schreiben,oeffentlich:false})).s,400);
gleich((await ruf({...schreiben,text:"x".repeat(97)})).s,400);
gleich((await ruf({...schreiben,text:"   "})).s,400);
const gast=await ruf({action:"join",token:A,name:"Lia",bild:9});
const gesendet=await ruf({...schreiben,name:"Falscher Name",raum:"ABCD"});
gleich(gesendet.s,200);
gleich(gesendet.beitrag.name,"Lia");
gleich(gesendet.beitrag.von,gast.id);
gleich(gesendet.beitrag.zeit,zeit);
gleich((await ruf({action:"platz"})).beitraege,[gesendet.beitrag]);
ok(!JSON.stringify(gesendet).includes("ABCD"));
ok(!JSON.stringify(gesendet).includes(A));
await ruf({action:"leave",token:A});
gleich((await ruf(schreiben)).s,409);
zeit+=86400000;
setzeLager(new Lager());
gleich((await ruf({action:"list"})).players,[]);
gleich((await ruf({action:"platz"})).beitraege,[gesendet.beitrag]);
zeit+=6*86400000;
gleich((await ruf({action:"platz"})).beitraege,[]);
// Gleichzeitige Beiträge erhalten eigene Schlüssel. Die Ansicht hat eine feste Obergrenze.
await ruf({action:"join",token:A,name:"Lia"});
await ruf({action:"join",token:B,name:"Kai"});
const parallel=await Promise.all([ruf(schreiben),ruf({...schreiben,token:B,text:"Dabei!"})]);
gleich(parallel.map(r=>r.s),[200,200]);
gleich((await ruf({action:"platz"})).beitraege.length,2);
for(let j=0;j<101;j++){
  const m={...parallel[0].beitrag,id:String(j),zeit:++zeit,text:String(j)};
  await kv.put("arcade:platz:v1:"+j,"1",{metadata:m});
}
setzeLager(new Lager());
const hundert=(await ruf({action:"platz"})).beitraege;
gleich(hundert.length,100);
gleich([hundert[0].text,hundert.at(-1).text],["1","100"]);
// Freunde bleiben privat und erreichbar, auch wenn der Anwesenheitseintrag weg ist.
{
  zeit+=3600000;
  kv.m.clear();setzeLager(new Lager());
  const mia=await ruf({action:"join",token:A,name:"Mia"});
  const tom=await ruf({action:"join",token:B,name:"Tom"});
  const frage={action:"post",token:A,name:"Mia",an:tom.id,art:"freund"};
  const einladen={...frage,art:"einladung",spiel:"spielraum",raum:"0123456789abcdefabcd",freund:true};
  gleich((await ruf(einladen)).s,403);
  gleich((await ruf(frage)).s,200);
  const brief=(await ruf({action:"holen",token:B})).post[0].id;
  const ja={action:"bestaetigen",token:B,an:mia.id,brief};
  gleich((await ruf({...ja,token:C})).s,409);
  gleich((await ruf(ja)).s,200);
  zeit+=16*60000;setzeLager(new Lager());
  await ruf({action:"join",token:A,name:"Mia"});
  const liste=await ruf({action:"list",token:A,freunde:true});
  gleich(liste.players.map(p=>p.id),[mia.id]);
  gleich(liste.freunde.map(p=>p.id),[tom.id]);
  gleich((await ruf({action:"list",freunde:true})).freunde,undefined);
  gleich((await ruf(einladen)).s,200);
  gleich((await ruf({action:"holen",token:B})).post[0].freund,true);
  zeit+=181000;
  gleich((await ruf({action:"holen",token:B})).post,[]);
  gleich((await ruf({action:"entfernen",token:B,an:mia.id})).s,200);
  gleich((await ruf(einladen)).s,403);
}
console.log("arcade-online: " + n + " Prüfungen grün");
