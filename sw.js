/* aban Arcade — Service Worker
   Strategie: HTML/Navigation = network-first (Spiele bleiben aktuell, wir deployen oft),
   statische Assets (js/vendor, models, icons, audio) = stale-while-revalidate,
   Offline-Fallback auf die zuletzt gecachte Seite bzw. den App-Hub. */
// Archivmodus. Bestehende Spielstände bleiben auf dem Gerät.
var ARCHIV = true;
var VERSION = "aban-arcade-v3";
var SHELL = [
  "/spiele",
  "/spiele.html",
  "/js/arcade.js",
  "/js/vendor/three.min.js",
  "/js/vendor/GLTFLoader.js",
  "/icons/arcade-app-192.png",
  "/icons/arcade-app-512.png",
  "/manifest.webmanifest"
];

self.addEventListener("install", function (e) {
  self.skipWaiting();
  if (ARCHIV) return;
  e.waitUntil(
    caches.open(VERSION).then(function (c) {
      // tolerant: einzelne fehlende Assets brechen die Installation nicht ab
      return Promise.all(SHELL.map(function (u) {
        return c.add(u).catch(function () {});
      }));
    })
  );
});

// Der Spiele-Worker gilt für die ganze Website. Sein Speicher kann sogar bei
// fetch mit no-store ein zurückgezogenes Kaufziel vor dem Netz liefern.
function istKitKaufOderLieferung(url) {
  return url.searchParams.has("session_id") ||
    /^\/(?:en\/)?shop(?:\.html)?\/?$/.test(url.pathname) ||
    /^\/(?:ki-sichtbarkeit-audit|notfall-ordner)(?:\.html)?\/?$/.test(url.pathname) ||
    /^\/data\/shop-products(?:-en)?\.json$/.test(url.pathname) ||
    /^\/js\/(?:shop-config(?:-en)?|kit-preis|kit-download|checkout-config)\.js$/.test(url.pathname) ||
    /^\/(?:en\/)?danke-kit(?:\.html)?\/?$/.test(url.pathname) ||
    /^\/api\/kit-download\/?$/.test(url.pathname) ||
    url.pathname.startsWith("/downloads/kits/");
}

async function spielespeicherBereinigen() {
  for (const name of await caches.keys()) {
    if (!name.startsWith("aban-arcade-")) continue;
    if (name !== VERSION) {
      if (!ARCHIV) await caches.delete(name);
      continue;
    }
    // Spiele in der aktuellen Version bleiben offline verfügbar.
    const cache = await caches.open(name);
    const eintraege = await cache.keys();
    const shop = eintraege.filter(req => istKitKaufOderLieferung(new URL(req.url)));
    await Promise.all(shop.map(req => cache.delete(req, {ignoreVary:true})));
  }
}

self.addEventListener("activate", function (e) {
  e.waitUntil(spielespeicherBereinigen().then(function () { return self.clients.claim(); }));
});

function isHTML(req) {
  return req.mode === "navigate" ||
    (req.headers.get("accept") || "").indexOf("text/html") !== -1;
}

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // fremde Hosts unangetastet
  if (istKitKaufOderLieferung(url)) return;
  if (url.pathname.startsWith("/gitarrenstudio")) return; // eigener Offline-Speicher
  if (url.pathname.startsWith("/api/") || url.pathname === "/manifest.webmanifest") return;
  if (url.pathname === "/api/spielserver") return; // Netzwerkdiagnose braucht aktuelle Daten
  if (url.pathname === "/api/umleitung") return; // kurzlebige Zugänge nie zwischenspeichern
  // Grosse Binaerdateien NICHT anfassen: clone/put von MB-GLBs brach auf manchen Geraeten
  // den Stream des Spiels ('Failed to fetch', User-Diagnose) und frisst Cache-Quota.
  if (url.pathname.indexOf("/models/") === 0 || url.pathname.indexOf("/audio/") === 0) return;

  if (ARCHIV && isHTML(req)) {
    e.respondWith(fetch(req));
    return;
  }
  if (isHTML(req)) {
    // network-first: immer die aktuelle Seite, offline aus dem Cache
    e.respondWith(
      fetch(req).then(function (res) {
        var copy = res.clone();
        caches.open(VERSION).then(function (c) { c.put(req, copy); });
        return res;
      }).catch(function () {
        return caches.match(req).then(function (m) {
          return m || caches.match("/spiele.html");
        });
      })
    );
    return;
  }

  // statische Assets: stale-while-revalidate
  e.respondWith(
    caches.match(req).then(function (cached) {
      var net = fetch(req).then(function (res) {
        if (res && res.status === 200) {
          var copy = res.clone();
          caches.open(VERSION).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () { return cached; });
      return cached || net;
    })
  );
});

// Der Push enthält weder Namen noch Raumcodes. Die private Zuordnung trägt
// nur die Briefnummer und wird beim Tippen im angemeldeten Profil geprüft.
async function einladung(){
  try {
    const sub=await self.registration.pushManager.getSubscription();
    if(!sub)return;
    const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(sub.endpoint));
    const token=Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,"0")).join("");
    const r=await fetch("/api/arcade-online",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({action:"pushInfo",token}),signal:AbortSignal.timeout(5000),cache:"no-store"});
    const info=await r.json();
    if(r.ok&&info.id&&info.bis>Date.now())return info;
  }catch{}
}
self.addEventListener("push", event => {
  if (ARCHIV) return;
  event.waitUntil((async()=>{
    const brief=await einladung();
    await self.registration.showNotification("Aban Arcade", {
      body:brief?"Ein Freund lädt dich ein. Tippe zum Beitreten.":"Neue Einladung oder Zusage. Tippe für deinen Spielraum.",
      icon:"/icons/arcade-app-192.png",tag:"aban-spielraum",renotify:true,
      data:{arcade:true,brief}
    });
  })());
});
self.addEventListener("notificationclick", event => {
  if (!event.notification.data?.arcade) return;
  event.notification.close();
  if (ARCHIV) return;
  event.waitUntil((async()=>{
    const brief=event.notification.data.brief;
    let tipp=false;
    try{
      const cache=await caches.open("spiel-tipp-v1");
      await cache.delete("/arcade-klick");
      if(brief?.bis>Date.now()){
        await cache.put("/arcade-klick",Response.json({id:brief.id,bis:Math.min(brief.bis,Date.now()+90000)}));
        tipp=true;
      }
    }catch{}
    const windows=await self.clients.matchAll({type:"window",includeUncontrolled:true});
    const lobby=windows.find(c=>/^\/spiele-duell(?:\.html)?$/.test(new URL(c.url).pathname));
    if(lobby){
      await lobby.focus();
      lobby.postMessage({arcade:"zurueck",tipp});
      return;
    }
    await self.clients.openWindow("/spiele-duell#anfragen");
  })());
});
