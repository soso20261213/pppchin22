// 同網域的 App 共用快取空間：只清自己前綴的舊快取，不動其他 App
const PREFIX="xiaozhu-dessert-";
const CACHE="xiaozhu-dessert-v93";
const ASSETS=["./","./index.html","./manifest.webmanifest?v=53","./icon-192-v53.png","./icon-512-v53.png","./apple-touch-icon-v53.png","./dogs-header.png?v=2"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;const u=new URL(e.request.url);if(u.origin!==self.location.origin)return;e.respondWith(fetch(e.request).then(r=>{if(r&&r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));}return r;}).catch(()=>caches.match(e.request,{ignoreSearch:true})));});
