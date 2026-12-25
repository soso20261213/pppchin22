// 同網域的 App 共用快取空間：只清自己前綴的舊快取，不動其他 App
const PREFIX="xiaozhu-dessert-";
const CACHE="xiaozhu-dessert-v99";
const ASSETS=["./","./index.html","./manifest.webmanifest?v=new2","./icons/icon-192-new2.png","./icons/icon-512-new2.png","./icons/apple-touch-icon-new2.png","./dogs-header.png?v=2"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;const u=new URL(e.request.url);if(u.origin!==self.location.origin)return;e.respondWith(fetch(e.request).then(r=>{if(r&&r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));}return r;}).catch(()=>caches.match(e.request,{ignoreSearch:true})));});
