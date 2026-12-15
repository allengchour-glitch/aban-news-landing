// Node-Test der gehärteten API: node functions/_api.test.mjs
// Ruft onRequestPost/onRequestOptions/onRequest mit gefälschten {request, env}-
// Kontexten direkt auf. Node 22 hat globale Request/Response/fetch.
// Der echte Claude-Pfad wird NICHT übers Netz aufgerufen — nur Fallback ohne
// Key sowie ein gemocktes globalThis.fetch für den Key-Pfad.
import { onRequest, onRequestPost, onRequestOptions } from "./api/hype-check.js";
import { onRequest as monitor } from "./monitor/[[datei]].js";

import { validateLicense } from "./_pro.mjs";
import { readFileSync } from "node:fs";
import vm from "node:vm";

let pass = 0, fail = 0;
function check(name, cond, extra = "") {
  if (cond) { pass++; console.log("  ✓ " + name); }
  else { fail++; console.log("  ✗ " + name + (extra ? "  → " + extra : "")); }
}

// --- Helfer zum Bauen von Requests / Kontexten ---
function req(method, { body, headers, contentType } = {}) {
  const h = new Headers(headers || {});
  if (contentType !== null && body !== undefined && !h.has("Content-Type")) {
    h.set("Content-Type", contentType || "application/json");
  }
  const init = { method, headers: h };
  if (body !== undefined && method !== "GET" && method !== "HEAD") {
    init.body = typeof body === "string" ? body : JSON.stringify(body);
  }
  return new Request("https://example.com/api/hype-check", init);
}
function ctx(method, opts, env = {}) {
  return { request: req(method, opts), env };
}
function hasSecurityHeaders(res) {
  return (
    res.headers.get("X-Content-Type-Options") === "nosniff" &&
    res.headers.get("Referrer-Policy") === "no-referrer" &&
    res.headers.get("Cache-Control") === "no-store"
  );
}

async function run() {
  {
    const aufruf = (pfad, method = "GET") => monitor({
      request: new Request("https://abannews.com" + pfad, { method }),
      next: () => new Response("Alte statische Kopie"),
    });
    const kurz = await aufruf("/monitor");
    const ziel = "/ki-sichtbarkeit-monitor.html";
    const regeln = readFileSync(new URL("../_redirects", import.meta.url), "utf8");
    check("Monitor: Kurzadresse führt weiterhin zur Angebotsseite", kurz.status === 301 &&
      kurz.headers.get("location") === "https://abannews.com" + ziel &&
      regeln.split("\n").some(zeile => zeile.trim().split(/\s+/).join(" ") === "/monitor " + ziel + " 301"));
    for (const [pfad, methode] of [["/monitor/", "GET"], ["/monitor/generate_report.py", "GET"],
      ["/monitor/ausgabe/test.html?stand=1", "GET"], ["/monitor/test.json", "HEAD"]]) {
      const res = await aufruf(pfad, methode);
      check("Monitor: keine statische Kopie für " + pfad,
        res.status === 404 && res.headers.get("cache-control") === "no-store" && !(await res.text()));
    }
  }
  // 1) analyze → 200 mit score/findings
  console.log("\nTest 1 — analyze:");
  {
    const res = await onRequestPost(ctx("POST", { body: { text: "Unsere revolutionäre Lösung ist ein Game-Changer!" } }));
    check("Status 200", res.status === 200, "status=" + res.status);
    const data = await res.json();
    check("hat score", typeof data.score === "number", "score=" + data.score);
    check("hat findings", Array.isArray(data.findings) && data.findings.length > 0);
    check("Security-Header gesetzt", hasSecurityHeaders(res));
    check("CORS gesetzt", res.headers.get("Access-Control-Allow-Origin") === "*");
  }

  // 2) rewrite ohne Key → Fallback
  console.log("\nTest 2 — rewrite ohne Key (Fallback):");
  {
    const res = await onRequestPost(ctx("POST", { body: { text: "Total mega revolutionärer Game-Changer!", action: "rewrite" } }, {}));
    check("Status 200", res.status === 200, "status=" + res.status);
    const data = await res.json();
    check("aiRewriteSource = fallback", data.aiRewriteSource === "fallback", "src=" + data.aiRewriteSource);
    check("aiRewrite vorhanden", typeof data.aiRewrite === "string" && data.aiRewrite.length > 0);
    check("kein aiRewriteError ohne Key", data.aiRewriteError === undefined);
  }

  // 3) bulk { texts: [...] } → results
  console.log("\nTest 3 — bulk:");
  {
    const res = await onRequestPost(ctx("POST", { body: { texts: ["Revolutionärer Game-Changer!", "Ich schreibe nüchtern und konkret."] } }));
    check("Status 200", res.status === 200, "status=" + res.status);
    const data = await res.json();
    check("count = 2", data.count === 2, "count=" + data.count);
    check("results Array", Array.isArray(data.results) && data.results.length === 2);
    check("result hat score", typeof data.results[0].score === "number");
    check("truncated false", data.truncated === false);
  }

  // 3b) bulk leere Liste → 400
  {
    const res = await onRequestPost(ctx("POST", { body: { texts: [] } }));
    check("leere Bulk-Liste → 400", res.status === 400, "status=" + res.status);
  }

  // 4) leerer Text → 400
  console.log("\nTest 4 — leerer Text:");
  {
    const res = await onRequestPost(ctx("POST", { body: { text: "   " } }));
    check("Status 400", res.status === 400, "status=" + res.status);
    const data = await res.json();
    check("error-Feld", typeof data.error === "string");
    check("Security-Header auch bei Fehler", hasSecurityHeaders(res));
  }

  // 5) kaputtes JSON → 400
  console.log("\nTest 5 — kaputtes JSON:");
  {
    const res = await onRequestPost(ctx("POST", { body: "{ not json", contentType: "application/json" }));
    check("Status 400", res.status === 400, "status=" + res.status);
    const data = await res.json();
    check("error = Ungültiger JSON-Body", /JSON/i.test(data.error || ""));
  }

  // 6) falsche Methode → 405 mit Allow
  console.log("\nTest 6 — falsche Methode (GET):");
  {
    const res = await onRequest(ctx("GET", {}));
    check("Status 405", res.status === 405, "status=" + res.status);
    check("Allow-Header POST, OPTIONS", res.headers.get("Allow") === "POST, OPTIONS", "allow=" + res.headers.get("Allow"));
    check("Security-Header bei 405", hasSecurityHeaders(res));
  }

  // 6b) onRequest leitet POST/OPTIONS korrekt weiter
  console.log("\nTest 6b — onRequest-Routing:");
  {
    const resPost = await onRequest(ctx("POST", { body: { text: "Game-Changer" } }));
    check("onRequest(POST) → 200", resPost.status === 200, "status=" + resPost.status);
    const resOpt = await onRequest(ctx("OPTIONS", {}));
    check("onRequest(OPTIONS) → 204", resOpt.status === 204, "status=" + resOpt.status);
  }

  // 7) falscher Content-Type → 415
  console.log("\nTest 7 — falscher Content-Type:");
  {
    const res = await onRequestPost(ctx("POST", { body: JSON.stringify({ text: "x" }), contentType: "text/plain" }));
    check("Status 415", res.status === 415, "status=" + res.status);
  }

  // 7b) fehlender Content-Type ist tolerant (kein 415)
  {
    const r = new Request("https://example.com/api/hype-check", { method: "POST", body: JSON.stringify({ text: "Revolutionärer Game-Changer" }) });
    // erzwingen, dass kein Content-Type gesetzt ist
    r.headers.delete("Content-Type");
    const res = await onRequestPost({ request: r, env: {} });
    check("fehlender Content-Type toleriert → 200", res.status === 200, "status=" + res.status);
  }

  // 8) zu großer Body (Content-Length) → 413
  console.log("\nTest 8 — zu großer Body:");
  {
    const r = new Request("https://example.com/api/hype-check", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Content-Length": String(700 * 1024) },
      body: JSON.stringify({ text: "x" }),
    });
    const res = await onRequestPost({ request: r, env: {} });
    check("Status 413 via Content-Length", res.status === 413, "status=" + res.status);
  }
  // 8b) zu großer Body ohne Content-Length (tatsächliche Länge) → 413
  {
    const big = "a".repeat(610 * 1024);
    const res = await onRequestPost(ctx("POST", { body: JSON.stringify({ text: big }) }));
    check("Status 413 via Body-Länge", res.status === 413, "status=" + res.status);
  }

  // 9) OPTIONS → 204 mit Security-Headern
  console.log("\nTest 9 — OPTIONS preflight:");
  {
    const res = onRequestOptions();
    check("Status 204", res.status === 204, "status=" + res.status);
    check("CORS-Methoden", (res.headers.get("Access-Control-Allow-Methods") || "").includes("POST"));
    check("Security-Header", hasSecurityHeaders(res));
  }

  // 10) Claude-Pfad mit gemocktem fetch (Key gesetzt) → claude-Quelle, kein Key-Leak
  // Umschreiben ist Pro-Funktion (functions/_pro.mjs) → Lizenzprüfung bei Lemon Squeezy mitmocken
  const PRO_OK = () => new Response(JSON.stringify({ valid: true, license_key: { status: "active" }, meta: {} }), {
    status: 200, headers: { "Content-Type": "application/json" },
  });
  console.log("\nTest 10 — Claude-Pfad (gemockt):");
  {
    const realFetch = globalThis.fetch;
    let sawKey = null;
    globalThis.fetch = async (url, init) => {
      if (String(url).includes("lemonsqueezy")) return PRO_OK();
      sawKey = init && init.headers && init.headers["x-api-key"];
      return new Response(JSON.stringify({ content: [{ type: "text", text: "Nüchtern umgeschrieben." }] }), {
        status: 200, headers: { "Content-Type": "application/json" },
      });
    };
    try {
      const res = await onRequestPost(ctx("POST", { body: { text: "Revolutionärer Game-Changer!", action: "rewrite", license_key: "test-lizenz-123" } }, { ANTHROPIC_API_KEY: "sk-test-secret-123456" }));
      const data = await res.json();
      check("aiRewriteSource = claude", data.aiRewriteSource === "claude", "src=" + data.aiRewriteSource);
      check("aiRewrite = Mock-Text", data.aiRewrite === "Nüchtern umgeschrieben.");
      check("Key wurde im Header gesendet", sawKey === "sk-test-secret-123456");
      const wholeBody = JSON.stringify(data);
      check("Key leakt NICHT in die Response", !wholeBody.includes("sk-test-secret-123456"));
    } finally {
      globalThis.fetch = realFetch;
    }
  }

  // 10b) Gegenprobe: ohne Pro-Lizenz wird Claude NICHT aufgerufen
  console.log("\nTest 10b — ohne Lizenz kein Claude-Aufruf:");
  {
    const realFetch = globalThis.fetch;
    let claudeGerufen = false;
    globalThis.fetch = async (url) => {
      if (String(url).includes("anthropic")) claudeGerufen = true;
      return new Response(JSON.stringify({ valid: false }), { status: 200, headers: { "Content-Type": "application/json" } });
    };
    try {
      const res = await onRequestPost(ctx("POST", { body: { text: "Revolutionärer Game-Changer!", action: "rewrite" } }, { ANTHROPIC_API_KEY: "sk-test-secret-123456" }));
      const data = await res.json();
      check("Claude nicht aufgerufen", !claudeGerufen);
      check("proRequired gesetzt", data.proRequired === true);
    } finally {
      globalThis.fetch = realFetch;
    }
  }

  // 11) Claude-Fehler (gemockter 500) → Fallback, Key leakt nicht in Error
  console.log("\nTest 11 — Claude-Fehler → Fallback ohne Key-Leak:");
  {
    const realFetch = globalThis.fetch;
    globalThis.fetch = async (url) =>
      String(url).includes("lemonsqueezy") ? PRO_OK() : new Response("server error", { status: 500 });
    try {
      const res = await onRequestPost(ctx("POST", { body: { text: "Revolutionärer Game-Changer!", action: "rewrite", license_key: "test-lizenz-123" } }, { ANTHROPIC_API_KEY: "sk-test-secret-123456" }));
      const data = await res.json();
      check("Fallback bei API-Fehler", data.aiRewriteSource === "fallback", "src=" + data.aiRewriteSource);
      check("aiRewriteError gesetzt", typeof data.aiRewriteError === "string");
      check("Key leakt NICHT in aiRewriteError", !String(data.aiRewriteError).includes("sk-test-secret-123456"));
      check("Key leakt NICHT in gesamter Response", !JSON.stringify(data).includes("sk-test-secret-123456"));
    } finally {
      globalThis.fetch = realFetch;
    }
  }

  console.log("\nTest 12 — Lizenzanbieter nach Störung wieder erreichbar:");
  for (const status of [401, 403, 429, 500, 503]) {
    const realFetch = globalThis.fetch;
    let calls = 0;
    globalThis.fetch = async () => {
      calls++;
      return calls === 1 ? new Response('{}', { status }) : PRO_OK();
    };
    try {
      const key = 'nur-demo-wiederanlauf-' + status;
      const first = await validateLicense(key, {});
      check(status + ': Störung gibt nicht frei', first.ok === false);
      const second = await validateLicense(key, {});
      check(status + ': erneute Prüfung nach Erholung erreicht Anbieter', calls === 2 && second.ok === true);
    } finally { globalThis.fetch = realFetch; }
  }
  {
    const realFetch = globalThis.fetch;
    globalThis.fetch = async () => new Response(JSON.stringify({valid:true,license_key:{status:'active'}}),{status:503});
    try {check('Fehlerstatus gibt auch mit widersprüchlichem Antwortkörper nicht frei',!(await validateLicense('nur-demo-http-fehlerkoerper',{})).ok);}
    finally {globalThis.fetch=realFetch;}
  }
  {
    const realFetch = globalThis.fetch;let calls = 0;
    globalThis.fetch = async () => { calls++;return new Response(JSON.stringify({valid:false,license_key:{status:'disabled'}}),{status:200}); };
    try {
      const a=await validateLicense('nur-demo-echt-ungueltig',{});
      const b=await validateLicense('nur-demo-echt-ungueltig',{});
      check('Bestätigt ungültiger Schlüssel bleibt gesperrt und zwischengespeichert',!a.ok&&!b.ok&&calls===1);
    } finally {globalThis.fetch=realFetch;}
  }

  console.log("\nTest 13 — Defekte Anbieterantwort ist keine Lizenzablehnung:");
  for (const [name, body] of [
    ['html', '<html>Wartung</html>'], ['leer', ''], ['objekt', '{}'],
    ['null', 'null'], ['liste', '[]'], ['falscher-typ', '{"valid":"false"}'],
    ['status-fehlt', '{"valid":true}'], ['status-leer', '{"valid":true,"license_key":{"status":""}}'],
  ]) {
    const realFetch=globalThis.fetch;let calls=0;
    globalThis.fetch=async()=>{calls++;return calls===1?new Response(body,{status:200}):PRO_OK();};
    try {
      const key='nur-demo-kaputte-antwort-'+name;
      const first=await validateLicense(key,{});
      check(name+': bleibt gesperrt, meldet Anbieterfehler',first.ok===false&&first.reason==='error');
      const second=await validateLicense(key,{});
      check(name+': manuelle Prüfung erreicht erholten Anbieter',calls===2&&second.ok===true);
    } finally {globalThis.fetch=realFetch;}
  }

  console.log("\nTest 14 — Feste Lizenzprüffrist mit Wiederanlauf:");
  for (const phase of ['transport', 'inhalt']) {
    const realFetch = globalThis.fetch, realSet = globalThis.setTimeout, realClear = globalThis.clearTimeout;
    const timers = new Map(); let timerId = 0, finish, signal, calls = 0;
    globalThis.setTimeout = (fn, ms) => { timers.set(++timerId, {fn, ms}); return timerId; };
    globalThis.clearTimeout = id => timers.delete(id);
    globalThis.fetch = async (_, init) => {
      calls++; signal = init.signal;
      const pending = new Promise(resolve => { finish = resolve; });
      return phase === 'transport' ? pending : {ok:true, json:() => pending};
    };
    try {
      const key = 'nur-demo-prueffrist-' + phase;
      let result;
      const pending = validateLicense(key, {}).then(value => { result = value; });
      for (let n=0; n<8; n++) await Promise.resolve();
      const deadline = [...timers.values()].find(t => t.ms === 8000);
      if (deadline) deadline.fn();
      for (let n=0; n<12; n++) await Promise.resolve();
      check(phase + ': endet gesperrt mit Anbieterfehler', result?.ok === false && result?.reason === 'error');
      check(phase + ': Signal abgebrochen, Timer entfernt, kein Retry', signal?.aborted === true && timers.size === 0 && calls === 1);
      finish(phase === 'transport' ? PRO_OK() : {valid:true,license_key:{status:'active'}});
      await pending;
      globalThis.fetch = async () => { calls++; return PRO_OK(); };
      const recovered = await validateLicense(key, {});
      check(phase + ': verspätete Antwort nicht gecacht, manuell erneut prüfbar', calls === 2 && recovered.ok === true);
      check(phase + ': Timer nach Erfolg entfernt', timers.size === 0);
    } finally { globalThis.fetch = realFetch; globalThis.setTimeout = realSet; globalThis.clearTimeout = realClear; }
  }

  console.log("\nTest 15 — Browser-Lizenzprüfung endet und bleibt manuell prüfbar:");
  const studioSource=readFileSync(new URL('../js/ki-studio.js',import.meta.url),'utf8');
  const validateSource=studioSource.slice(studioSource.indexOf('  var validationRequest ='),studioSource.indexOf('  var unlockBtn ='));
  for(const phase of ['transport','inhalt']) for(const quiet of [false,true]){
    const timers=new Map();let timerId=0,calls=0,finish,signal,unlocked=false;
    const btn={disabled:false,textContent:'Freischalten'},sub={textContent:''},saved=[];
    const context={AbortController,Promise,JSON,Error,
      $:()=>btn,subEl:sub,KEY:'demo',key:'demo-gespeichert',
      T:{working:'Arbeite',unlock:'Freischalten',licenseUnavailable:'Bitte nicht nochmals kaufen',invalid:'Ungültig'},
      localStorage:{setItem:(...args)=>saved.push(args)},setUnlocked:on=>{unlocked=on;},applyTier:()=>{},
      setTimeout:(fn,ms)=>{timers.set(++timerId,{fn,ms});return timerId;},clearTimeout:id=>timers.delete(id),
      fetch:async(_,opts)=>{calls++;signal=opts.signal;const pending=new Promise(resolve=>{finish=resolve;});
        return phase==='transport'?pending:{ok:true,json:()=>pending};}
    };
    vm.createContext(context);vm.runInContext(validateSource,context);
    context.validate('demo-schluessel',quiet);
    await new Promise(resolve=>setImmediate(resolve));
    const timer=[...timers.values()].find(t=>t.ms===15000);
    check(phase+'/'+quiet+': feste 15-Sekundenfrist vorhanden',!!timer);
    if(timer)timer.fn();await new Promise(resolve=>setImmediate(resolve));
    check(phase+'/'+quiet+': Störung klar benannt, Knopf wieder bedienbar',sub.textContent.includes('nicht nochmals kaufen')&&!btn.disabled);
    check(phase+'/'+quiet+': kein Retry, Signal abgebrochen, Timer entfernt',calls===1&&signal?.aborted===true&&timers.size===0);
    check(phase+'/'+quiet+': gespeicherten Schlüssel erhalten, keine Freigabe',context.key==='demo-gespeichert'&&!unlocked&&saved.length===0);
    finish(phase==='transport'?{ok:true,json:async()=>({valid:true,tier:'monthly'})}:{valid:true,tier:'monthly'});
    await new Promise(resolve=>setImmediate(resolve));
    check(phase+'/'+quiet+': verspätete Antwort gibt nicht frei',!unlocked&&saved.length===0);
    context.fetch=async()=>{calls++;return {ok:true,json:async()=>({valid:true,tier:'monthly'})};};
    context.validate('demo-schluessel',false);await new Promise(resolve=>setImmediate(resolve));
    check(phase+'/'+quiet+': manuelle Prüfung nach Erholung erfolgreich',calls===2&&unlocked&&!btn.disabled&&timers.size===0);
  }

  console.log("\nTest 16 — Browser verlangt erfolgreiche eindeutige Lizenzantwort:");
  const brokenReplies=[['HTTP403',403,{valid:true}],['HTTP429',429,{valid:true}],
    ['HTTP500',500,{valid:true}],['Textfalse',200,{valid:'false'}],
    ['Texttrue',200,{valid:'true'}],['Zahl',200,{valid:1}],['leer',200,{}],
    ['null',200,null],['Liste',200,[]]];
  for(const [name,status,data] of [...brokenReplies,['ungueltig',200,{valid:false,status:'invalid'}]]){
    let unlocked=false,calls=0;const saved=[],timers=new Map();let id=0;
    const btn={disabled:false},sub={textContent:''};
    const context={AbortController,Promise,JSON,Error,Array,
      $:()=>btn,subEl:sub,KEY:'demo',key:'demo-gespeichert',
      T:{working:'Arbeite',unlock:'Freischalten',licenseUnavailable:'Bitte nicht nochmals kaufen',invalid:'Ungültig'},
      localStorage:{setItem:(...a)=>saved.push(a)},setUnlocked:on=>{unlocked=on;},applyTier:()=>{},
      setTimeout:fn=>{timers.set(++id,fn);return id;},clearTimeout:id=>timers.delete(id),
      fetch:async()=>{calls++;return {ok:status>=200&&status<300,json:async()=>data};}
    };
    vm.createContext(context);vm.runInContext(validateSource,context);context.validate('demo-neuer-schluessel',false);
    await new Promise(resolve=>setImmediate(resolve));
    check(name+': keine falsche Freigabe und kein Überschreiben',!unlocked&&saved.length===0&&context.key==='demo-gespeichert');
    check(name+': richtige Fehlermeldung und wieder bedienbar',!btn.disabled&&timers.size===0&&sub.textContent===(name==='ungueltig'?'Ungültig':'Bitte nicht nochmals kaufen'));
    context.fetch=async()=>{calls++;return {ok:true,json:async()=>({valid:true,tier:'monthly'})};};
    context.validate('demo-neuer-schluessel',false);await new Promise(resolve=>setImmediate(resolve));
    check(name+': einmal manuell nach Erholung freischaltbar',calls===2&&unlocked&&saved.length===1&&context.key==='demo-neuer-schluessel');
  }

  console.log("\nTest 17 — Cockpit-Lizenzantwort und manuelle Wiederaufnahme:");
  const cockpitSource=readFileSync(new URL('../cockpit-app.html',import.meta.url),'utf8');
  const cockpitValidate=cockpitSource.slice(cockpitSource.indexOf('  if($("#pro_activate"))'),cockpitSource.indexOf('  if($("#pro_remove"))'));
  function cockpitHarness(fetcher){
    const timers=new Map(),saved=[],messages=[];let id=0,click;
    const btn={disabled:false,textContent:'Freischalten',addEventListener:(_,fn)=>{click=fn;}},input={value:'demo-neuer-schluessel'},status={textContent:''};
    const context={AbortController,Promise,JSON,Error,Array,
      $:selector=>selector==='#pro_activate'?btn:selector==='#pro_key'?input:status,
      set:(...args)=>saved.push(args),renderProStatus:()=>{},toast:msg=>messages.push(msg),fetch:fetcher,
      setTimeout:(fn,ms)=>{timers.set(++id,{fn,ms});return id;},clearTimeout:tid=>timers.delete(tid)};
    vm.createContext(context);vm.runInContext(cockpitValidate,context);
    return {context,btn,input,status,timers,saved,messages,click:()=>click.call(btn)};
  }
  for(const [name,status,data] of [...brokenReplies,['stoerung',200,{valid:false,status:'error'}],['ungueltig',200,{valid:false,status:'invalid'}]]){
    let calls=0;const h=cockpitHarness(async()=>{calls++;return {ok:status>=200&&status<300,json:async()=>data};});
    h.click();await new Promise(resolve=>setImmediate(resolve));
    check('Cockpit '+name+': keine Freigabe oder gespeicherten Daten überschrieben',h.saved.length===0);
    check('Cockpit '+name+': richtige Meldung, Schlüssel und Bedienung erhalten',!h.btn.disabled&&h.timers.size===0&&h.input.value==='demo-neuer-schluessel'&&
      (name==='ungueltig'?h.messages.some(m=>m.includes('ungültig')):h.status.textContent.includes('nicht nochmals kaufen')));
    h.context.fetch=async()=>{calls++;return {ok:true,json:async()=>({valid:true,tier:null})};};
    h.click();await new Promise(resolve=>setImmediate(resolve));
    check('Cockpit '+name+': genau eine manuelle Wiederprüfung gibt frei',calls===2&&h.saved.length===1&&h.saved[0][0]==='abanCockpit_pro'&&h.saved[0][1].ok===true&&h.saved[0][1].key==='demo-neuer-schluessel'&&!h.btn.disabled&&h.timers.size===0);
  }
  for(const phase of ['transport','inhalt']){
    let calls=0,finish,signal;
    const h=cockpitHarness(async(_,opts)=>{calls++;signal=opts.signal;const pending=new Promise(resolve=>{finish=resolve;});return phase==='transport'?pending:{ok:true,json:()=>pending};});
    h.click();await new Promise(resolve=>setImmediate(resolve));
    h.click();await new Promise(resolve=>setImmediate(resolve)); // Während pending kein zweiter Abruf.
    const timer=[...h.timers.values()].find(t=>t.ms===15000);
    check('Cockpit '+phase+': feste 15-Sekundenfrist vorhanden',!!timer);
    if(timer)timer.fn();await new Promise(resolve=>setImmediate(resolve));
    check('Cockpit '+phase+': beendet, kein Retry, Signal und Timer bereinigt',calls===1&&signal?.aborted===true&&!h.btn.disabled&&h.timers.size===0);
    check('Cockpit '+phase+': Schlüssel erhalten und Störung erklärt',h.saved.length===0&&h.input.value==='demo-neuer-schluessel'&&h.status.textContent.includes('nicht nochmals kaufen'));
    finish(phase==='transport'?{ok:true,json:async()=>({valid:true})}:{valid:true});await new Promise(resolve=>setImmediate(resolve));
    check('Cockpit '+phase+': verspätete Freigabe ignoriert',h.saved.length===0);
    h.context.fetch=async()=>{calls++;return {ok:true,json:async()=>({valid:true})};};
    h.click();await new Promise(resolve=>setImmediate(resolve));
    check('Cockpit '+phase+': manuelle Wiederaufnahme möglich',calls===2&&h.saved.length===1&&!h.btn.disabled&&h.timers.size===0);
  }

  console.log("\nTest 18 — Cockpit-Update erreicht den Offline-Cache:");
  {
    const handlers={},alt='aban-cockpit-v4',fremd='andere-app',cache=new Map([[alt,new Map([['/cockpit-app.html','Altstand']])],[fremd,new Map()]]);
    let skipped=false,claimed=false,network=0;
    const sw={location:{origin:'https://demo.invalid'},addEventListener:(name,fn)=>{handlers[name]=fn;},skipWaiting:async()=>{skipped=true;},clients:{claim:async()=>{claimed=true;}}};
    const context={URL,Promise,self:sw,
      caches:{open:async name=>{if(!cache.has(name))cache.set(name,new Map());return {addAll:async paths=>{paths.forEach(path=>cache.get(name).set(path,'Neuer Appstand'));}};},
        keys:async()=>[...cache.keys()],delete:async name=>cache.delete(name),match:async key=>{for(const values of cache.values())if(values.has(key))return values.get(key);}},
      fetch:async()=>{network++;throw new Error('Kein Netz in dieser Offline-Prüfung');}};
    vm.createContext(context);vm.runInContext(readFileSync(new URL('../cockpit-sw.js',import.meta.url),'utf8'),context);
    check('Cockpit: neuer Cache getrennt vom installierten Altstand',context.CACHE!==alt);
    let pending;handlers.install({waitUntil:p=>{pending=p;}});await pending;
    check('Cockpit: neue App precached, Altstand noch bis Aktivierung erhalten',cache.get(context.CACHE).get('/cockpit-app.html')==='Neuer Appstand'&&cache.has(alt)&&skipped);
    handlers.activate({waitUntil:p=>{pending=p;}});await pending;
    check('Cockpit: nur alter eigener Cache entfernt, Clients übernommen',!cache.has(alt)&&cache.has(fremd)&&claimed);
    for(const path of ['/cockpit-app','/cockpit-app.html']){
      handlers.fetch({request:{method:'GET',url:'https://demo.invalid'+path},respondWith:p=>{pending=p;}});
      check('Cockpit '+path+': aktualisierte App offline erreichbar',await pending==='Neuer Appstand'&&network===0);
    }
    let touched=false;handlers.fetch({request:{method:'POST',url:'https://demo.invalid/api/pro-validate'},respondWith:()=>{touched=true;}});
    check('Cockpit: Lizenz-POST wird nicht offline beantwortet',!touched);
  }

  console.log("\n" + (fail === 0 ? "✅ ALLE TESTS BESTANDEN" : "❌ " + fail + " FEHLER") +
    "  (" + pass + " ok, " + fail + " fehlerhaft)");
  process.exit(fail === 0 ? 0 : 1);
}

run().catch((e) => { console.error(e); process.exit(1); });
