// 同網域的 App 共用快取空間：只清自己前綴的舊快取，不動其他 App（v129，語音查詢無確認輸入框、查到即自動停收音）
const PREFIX="xiaozhu-dessert-";
const CACHE="xiaozhu-dessert-v129";
const ASSETS=["./","./index.html","./manifest.webmanifest?v=new8","./icons/icon-192-v8.png","./icons/icon-512-v8.png","./icons/apple-touch-icon-v8.png","./dogs-header.png?v=2"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.allSettled(ASSETS.map(a=>c.add(a)))).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener("fetch",e=>{
  if(e.request.method!=="GET")return;
  const u=new URL(e.request.url);
  // 外部 API／圖資不攔截、不進快取，失效時由頁面各自降級
  if(u.origin!==self.location.origin)return;
  // 只處理自己 scope 內的檔案，不碰同網域其他 App
  const scope=new URL(self.registration.scope);
  if(!u.pathname.startsWith(scope.pathname))return;
  e.respondWith(fetch(e.request).then(r=>{
    if(r&&r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy)).catch(()=>{});}
    return r;
  }).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(hit=>hit||(e.request.mode==="navigate"?caches.match("./index.html"):new Response("",{status:504,statusText:"offline"})))));
});
