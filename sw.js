// Топчо: работи без интернет. Сменяй CACHE при нова версия.
const CACHE='topcho-5.0';
const FILES=['./','index.html','path10.html','friends.html','words.js','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png'];
// Cloudflare пренасочва .html адресите; пренасочен отговор не може да се ползва за страница/iframe, затова го преопаковаме.
const clean=r=>r.redirected?r.blob().then(b=>new Response(b,{status:200,headers:r.headers})):r;
const grab=f=>fetch(f).then(clean);
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.all(FILES.map(f=>grab(f).then(r=>c.put(f,r))))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).then(clean).catch(()=>caches.match('index.html'))))});
